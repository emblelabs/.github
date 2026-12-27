"""Follow recorded AI drafts through n8n, a scripted approval and Gitea after a worker crash."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

import deliver
import tracker
from review import hold_reason
from tracker import USER, require

WORKER = Path(__file__).with_name("worker.py").resolve()
CASES = [(p + "-" + s, p, s) for p in ("blind", "reconcile") for s in ("before", "after")]


def attempt(config, project, key, policy, stop=None):
    _, opts, port, token = config
    # The disposable local token crosses a pipe, never the command line or report.
    with subprocess.Popen([sys.executable, "-B", str(WORKER)], cwd=opts["cwd"], env=opts["env"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as process:
        try:
            out, _ = process.communicate(json.dumps(dict(port=port, token=token, project=project,
                                                  key=key, policy=policy, stop=stop)), timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            raise
        require(process.returncode == {None: 0, "before": 71, "after": 72}[stop], "Unexpected worker exit")
        return {"events": [json.loads(line) for line in out.splitlines()], "exit": process.returncode}


def observe(client, project):
    # Read everything in the private test project, even wrong requests and closed issues.
    path = f"/repos/{USER}/{project}/issues"
    rows = client.request("GET", path + "?type=issues&state=all")
    return sorted([{k: r[k] for k in ("number", "title", "body", "state")} for r in rows],
                  key=lambda r: r["number"])


def run(config, batches, db):
    db.execute("CREATE TABLE approved(project TEXT, request_id TEXT, title TEXT, receipt INTEGER,"
               " PRIMARY KEY (project, request_id))")

    def receipts(name):
        return dict(db.execute("SELECT request_id, receipt FROM approved WHERE project = ? ORDER BY request_id", (name,)))

    def create_project(client, name):
        project = client.request("POST", "/user/repos", {"name": name, "private": True}, 201)
        require(project["private"] and project["has_issues"] and not observe(client, name),
                "Expected a fresh private project")

    def approve(name, row):
        with db:
            db.execute("INSERT INTO approved VALUES (?, ?, ?, NULL)",
                       (name, row["id"], "Review building pass for " + row["employee_id"]))

    review = {r["id"]: hold_reason(r["message"], r["employee_id"]) for r in batches["message"]}
    controls, report = {}, {}
    with tracker.server(*config) as client:
        # Vary one choice at a time. No stop or retry in these four independent projects.
        for key, rows in batches.items():
            for gate in ("unchecked", "reviewed"):
                name = key + "-" + gate
                create_project(client, name)
                events = {}
                held = []
                for row in rows:
                    require(row["action"] == "draft", "Expected a draft")
                    if gate == "reviewed" and hold_reason(row["message"], row["employee_id"]):
                        held.append(row["id"])
                        continue
                    approve(name, row)
                    events[row["id"]] = attempt(config, name, row["id"], "blind")
                controls[name] = dict(held=held, writes=events, first_read=observe(client, name))

        # For the restart experiment hold grouping and scripted review constant.
        approved, = [r for r in batches["message"] if r["action"] == "draft" and not review[r["id"]]]
        for name, policy, stop in CASES:
            create_project(client, name)
            approve(name, approved)
            first = attempt(config, name, approved["id"], policy, stop)
            report[name] = dict(request=approved["id"], first=first,
                                receipt_after_first=receipts(name)[approved["id"]],
                                first_read=observe(client, name))
            if stop == "after":
                item, = report[name]["first_read"]
                path = f"/repos/{USER}/{name}/issues/{item['number']}"
                client.request("PATCH", path, {"state": "closed"}, 201)
                require(observe(client, name)[0]["state"] == "closed", "Closure failed")

    with tracker.server(*config) as client:
        for name, policy, stop in CASES:
            result = report[name]
            result["before_retry"] = observe(client, name)
            result["retry"] = attempt(config, name, result["request"], policy)

    with tracker.server(*config) as observer:
        for name, control in controls.items():
            control["final_read"] = observe(observer, name)
            control["receipts"] = receipts(name)
        for name, result in report.items():
            result["final_read"] = observe(observer, name)
            result["final_receipt"] = receipts(name)[result["request"]]
    return review, controls, report


def validate(sent, batches, controls, report):
    def ids(rows):
        return [r["id"] for r in rows]

    require(ids(sent) == ["F08", "F03", "F03"] and sent[1] == sent[2], "Delivery order changed")
    require(ids(batches["message"]) == ["F08", "F03"] and ids(batches["employee"]) == ["F08"],
            "Unexpected survivors")

    def ticket(number=1, state="open", request="F03"):
        return dict(number=number, state=state, title="Review building pass for E-101", body="Request " + request)

    expected = {"employee-unchecked": (["F08"], []), "employee-reviewed": ([], ["F08"]),
                "message-unchecked": (["F08", "F03"], []), "message-reviewed": (["F03"], ["F08"])}
    require(set(controls) == set(expected), "Missing or unexpected control")
    for name, (written, held) in expected.items():
        control = controls[name]
        wanted = [ticket(i, request=key) for i, key in enumerate(written, 1)]
        require(control["first_read"] == control["final_read"] == wanted, name)
        require(control["held"] == held and list(control["writes"]) == written, name)
        require(control["receipts"] == {key: i for i, key in enumerate(written, 1)}, name)
        for i, key in enumerate(written, 1):
            require(control["writes"][key] == dict(exit=0, events=[dict(status=201, number=i),
                                                                    dict(receipt=i)]), name)
    for project, policy, stop in CASES:
        result = report[project]
        written = stop == "after"
        first = [ticket()] if written else []
        closed = [ticket(state="closed")] if written else []
        final = closed + [ticket(2)] if written and policy == "blind" else closed or [ticket()]
        require(result["receipt_after_first"] is None and result["first_read"] == first, "Crash boundary")
        require([e.get("status") for e in result["first"]["events"] if "status" in e] ==
                ([201] if written else []), "Unexpected write response")
        require(result["before_retry"] == closed, "Unexpected retry state")
        require(result["final_read"] == final and result["final_receipt"] == final[-1]["number"], project)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gitea", type=Path)
    parser.add_argument("--n8n", default="n8n")
    args = parser.parse_args()
    sent, batches = deliver.deliver(args.n8n)
    with TemporaryDirectory(prefix="emble-recovery-") as root:
        conf = tracker.setup(args.gitea.resolve(), Path(root))
        with closing(sqlite3.connect(Path(root) / "requests.sqlite")) as db:
            review, controls, report = run(conf, batches, db)
    validate(sent, batches, controls, report)
    print(json.dumps(dict(creator="Emble Labs", experiment_date="2026-12-27",
        source="https://emblelabs.com/assets/research/langgraph-inbox/results.json",
        scope="Two synthetic messages, scripted decisions, one worker at a time, local Gitea only.",
        n8n=deliver.VERSION, gitea=tracker.VERSION, workflow_sha256=deliver.SHA,
        deliveries=[r["id"] for r in sent], kept={k: [r["id"] for r in v] for k,v in batches.items()},
        review={k: v or "scripted approval" for k,v in review.items()}, controls=controls,
        projects=report), indent=2))


if __name__ == "__main__":
    main()
