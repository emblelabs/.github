"""Observe the approval step of the frozen Emble Labs email experiment.

Run with Python 3.12 and the pinned dependencies from the published archive.
Usage: python -I -B replay_approval.py path/to/extracted-archive
No model, network calls, email delivery or persistent database required.
"""
import argparse
from contextlib import closing
import csv
from hashlib import sha256
from importlib.metadata import version
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
from runpy import run_path
from types import SimpleNamespace

FILES = {
    "evaluate.py": "7b088180370e8d714e1b7fd1577d546eeb5dc9b0a4b275286119a303fe22da83",
    "followup.json": "ee9820867ffc93b65093f0b445c14f0a9fdd1ccee4e8ecb498210563618af386",
    "comparison.csv": "4f1386146723d63828b4750df941380e6b709e2aaccda7f58a1666337dd13322",
    "requirements.txt": "137c3724c2d70d728dcd6766d0540c75d57078311a37f4309042b4b5acde5195",
}


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


def load_fixture(folder):
    text = {}
    for name, digest in FILES.items():
        raw = (folder / name).read_bytes()
        check(sha256(raw).hexdigest() == digest, f"Unexpected release of {name}")
        text[name] = raw.decode()
    check(version("langgraph") == "1.3.6", "Use the pinned LangGraph release.")
    os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", LANGCHAIN_TRACING="false")
    module = SimpleNamespace(**run_path(str(folder / "evaluate.py")))
    proposals = [row for row in csv.DictReader(StringIO(text["comparison.csv"]))
                 if row["id"].startswith("F")]
    labels = json.loads(text["followup.json"])
    ids = [f"F{i:02d}" for i in range(1, 13)]
    check([r["id"] for r in proposals] == [c["id"] for c in labels] == ids, "Bad case order")
    return module, proposals, labels


def observe(module, original, proposal, decision):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE tickets(employee TEXT NOT NULL)")
        graph = module.workflow(lambda _: dict(proposal), db)
        config = {"configurable": {"thread_id": "one-email"}}
        state = graph.invoke({"message": original}, config)
        check(not db.execute("SELECT * FROM tickets").fetchall(), "Write before review")
        interrupts = state.get("__interrupt__", ())
        payload, source = None, None
        if interrupts:
            item, = interrupts
            payload = item.value
            checkpoint = graph.get_state(config).values
            source = checkpoint["message"]
            check(payload == proposal == checkpoint["prediction"], "Unexpected approval payload")
            check(source == original, "Different source message")
            graph.invoke(module.Command(resume=decision), config)
        saved = [row[0] for row in db.execute("SELECT employee FROM tickets")]
        return state["outcome"], payload, source, saved


def replay(folder):
    module, proposals, labels = load_fixture(folder)
    results = []
    for row, case in zip(proposals, labels, strict=True):
        # The graph gets the raw input and a frozen proposal. Score labels stay outside.
        proposal = {k: row[k] for k in ("action", "employee_id")}
        a = observe(module, case["message"], proposal, "approve")
        b = observe(module, case["message"], proposal, "decline")
        stage, value, source, saved = a
        check(a[:3] == b[:3] and stage == row["stage"], "Different checkpoints")
        check((value is not None) == (stage == "approval"), "Unexpected approval count")
        check(saved == ([proposal["employee_id"]] if value else []) and b[3] == [], "Wrong record")
        check((len(saved), len(b[3])) == (int(row["if_approved"]), int(row["if_declined"])),
              "Results disagree with the experiment")
        check((case["action"], case["employee_id"]) == (row["expected"], row["expected_id"]),
              "Published labels differ")
        results.append({"case": case["id"], "stage": stage, "value": value, "message": source,
                        "approve": saved, "decline": b[3], "label": case["action"],
                        "target": [case["employee_id"]] if case["action"] == "draft" else []})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    for observation in replay(args.folder.resolve()):
        print(json.dumps(observation, sort_keys=True, separators=(",", ":")))
