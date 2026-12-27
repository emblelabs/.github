#!/usr/bin/env python3
"""Exercise an inactive workflow in a disposable local n8n 2.50.20 database."""
from pathlib import Path
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "draft-replay.json"
BINARY = shutil.which(sys.argv[1] if len(sys.argv) > 1 else "n8n")
VERSION = "2.50.20"
CASES = {
    # delivery order, survivors under employee_id
    "as_supplied": ("F02 F03 F04 F08 F09 F11 F03", "F02 F04"),
    "valid_drafts_first": ("F03 F04 F09 F02 F08 F11 F03", "F03 F04"),
    "unrelated_requests_first": ("F08 F11 F02 F03 F04 F09 F03", "F08 F11"),
}
MATCHES = {"F03", "F04", "F09"}
EXPECTED = {"F02": "clarify", "F03": "draft", "F04": "draft",
            "F08": "skip", "F09": "draft", "F11": "skip"}


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def workflow_data():
    original = json.loads(SOURCE.read_bytes())
    allowed = {"manualTrigger", "set", "splitOut", "removeDuplicates", "if", "noOp", "stickyNote"}
    check(original["active"] is False, "Use the inactive example.")
    for node in original["nodes"]:
        check(node["type"] in {"n8n-nodes-base." + name for name in allowed}
              and "credentials" not in node, "Unexpected node or credentials.")
    pos, = [i for i, n in enumerate(original["nodes"]) if n["type"] == "n8n-nodes-base.set"]
    seed = json.loads(original["nodes"][pos]["parameters"]["jsonOutput"])["drafts"]
    lookup = {r["id"]: r for r in seed}
    check(seed[1] == seed[-1] and [r["id"] for r in seed] == CASES["as_supplied"][0].split(),
          "The fixture must include exactly one identical F03 retry.")
    check({k: v["expected"] for k, v in lookup.items()} == EXPECTED
          and all(v["action"] == "draft" for v in seed), "Check the saved answer key.")
    for number, (case, (order, _)) in enumerate(CASES.items(), 1):
        workflow = copy.deepcopy(original)
        # IDs exist only inside this temporary database.
        workflow["id"] = f"embleDedupTest{number:02}"
        if case != "as_supplied":
            workflow["name"] += " " + case
            workflow["nodes"][pos]["parameters"]["jsonOutput"] = json.dumps(
                {"drafts": [lookup[key] for key in order.split()]}, ensure_ascii=False)
        yield workflow


def grade(raw, case):
    # Some n8n builds write startup messages before the --rawOutput JSON.
    begin = next((i for i, row in enumerate(raw.splitlines()) if row.strip() == "{"), None)
    check(begin is not None, "No CLI execution result.")
    result = json.JSONDecoder().raw_decode("\n".join(raw.splitlines()[begin:]))[0]
    check(result["finished"] and result["status"] == "success" and result["mode"] == "cli",
          f"n8n failed in {case}")
    runs = result["data"]["resultData"]["runData"]

    def ids(name, index=0):
        if name not in runs:
            return []
        row, = runs[name]
        check(row["executionStatus"] == "success", f"Failed node {name}")
        return [item["json"]["id"] for item in row["data"]["main"][index]]

    delivery_order, employee_ids = CASES[case]
    actual = ids("Split deliveries")
    check(actual == delivery_order.split(), f"Unexpected input in {case}")
    report = {"deliveries": actual}
    for key, expected in [("message", list(dict.fromkeys(actual))), ("employee", employee_ids.split())]:
        kept = ids("Keep one per " + key)
        check(kept == expected, f"Unexpected {key} survivors in {case}")
        report[key] = {"kept": kept}
        for index, outcome in enumerate(("matches", "mismatches")):
            matches = ids(f"{key.title()} key {outcome}")
            wanted = [i for i in expected if (i in MATCHES) == (index == 0)]
            check(matches == ids(f"Grade {key} group", index) == wanted,
                  f"Unexpected {key} {outcome} in {case}")
            report[key][outcome] = matches
    return report


def main():
    check(BINARY, "Pass the path to an installed n8n executable.")
    cli = [str(Path(BINARY).absolute())]
    if sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").exists():
        cli = ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"] + cli
    with tempfile.TemporaryDirectory(prefix="emble-n8n-") as scratch:
        # No inherited n8n account, DB, integration or license settings.
        env = dict(PATH=os.environ["PATH"], HOME=scratch, TMPDIR=scratch, N8N_USER_FOLDER=scratch,
                   N8N_DIAGNOSTICS_ENABLED="false", N8N_VERSION_NOTIFICATIONS_ENABLED="false",
                   N8N_TEMPLATES_ENABLED="false", N8N_PERSONALIZATION_ENABLED="false",
                   N8N_COMMUNITY_PACKAGES_ENABLED="false", N8N_LOG_LEVEL="info",
                   N8N_LISTEN_ADDRESS="127.0.0.1", N8N_EXPRESSION_ENGINE="quickjs",
                   # No Code nodes. Select the inert backend to avoid a task-runner listener.
                   N8N_CODE_TASKS_BACKEND="sandbox", N8N_CODE_SANDBOX_URL="http://127.0.0.1:1",
                   N8N_CODE_SANDBOX_API_KEY="unused")

        def call(*args):
            return subprocess.run(cli + list(args), env=env, cwd=scratch, check=True, timeout=120,
                                  stdout=subprocess.PIPE, text=True).stdout

        version = call("--version").strip()
        check(version == VERSION, f"Expected n8n {VERSION}, found {version}.")
        examples = list(workflow_data())
        Path(scratch, "cases.json").write_text(json.dumps(examples), encoding="utf-8")
        call("import:workflow", "--input=cases.json")
        output = {"n8n": version, "workflow_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest()}
        for case, wf in zip(CASES, examples):
            output[case] = grade(call("execute", "--id=" + wf["id"], "--rawOutput"), case)
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
