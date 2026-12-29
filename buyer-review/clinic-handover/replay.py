"""Replay two fictional administrative workflows in a new, local SQLite database."""
import argparse
import csv
from pathlib import Path
import sqlite3
import tempfile

BASE = Path(__file__).resolve().parent
ACTIONS = ("verify packet", "book admin review")
POLICIES = ("shortcut", "checked")

SCHEMA = """
CREATE TABLE tasks (
    row_id INTEGER PRIMARY KEY, case_id TEXT, task TEXT, team TEXT,
    accepted_by TEXT DEFAULT '', due TEXT, status TEXT DEFAULT 'open'
);
CREATE TABLE receipts (case_id TEXT, step INTEGER, recipient TEXT);
CREATE TABLE history (step INTEGER, at TEXT, case_id TEXT, event TEXT, decision TEXT);
"""


def read(root, name):
    with (root / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def apply(db, row, checked):
    case, action, team, due = (row[k] for k in ("case_id", "task", "team", "next_due"))
    event = row["event"]
    if event in ("request", "letter"):
        if checked and db.execute("SELECT 1 FROM tasks WHERE case_id=?", (case,)).fetchone():
            return "duplicate ignored"
        for item in ([action] if event == "request" else ACTIONS):
            # The initial desk already owns new callbacks. Letter actions need acceptance.
            db.execute("INSERT INTO tasks(case_id,task,team,accepted_by,due) VALUES(?,?,?,?,?)",
                       (case, item, team, team if event == "request" else "", due))
        return "opened"
    if event in ("call_failed", "text_failed"):
        # The shortcut mistakes an attempted contact for a completed task.
        db.execute("UPDATE tasks SET due=?, status=? WHERE case_id=? AND task=?",
                   (due, "open" if checked else "closed", case, action))
        return "retry pending" if checked else "closed on attempt"
    if event == "shift":
        db.execute("UPDATE tasks SET team=?,accepted_by=? WHERE case_id=? AND task=?",
                   (team, "" if checked else team, case, action))
        return "offered" if checked else "assumed acceptance"
    if event == "accept":
        if checked:
            count = db.execute("""UPDATE tasks SET accepted_by=? WHERE case_id=? AND task=?
                                  AND team=? AND status='open'""", (team, case, action, team)).rowcount
            return "accepted" if count else "rejected"
        # One click acknowledges the entire case, including unrelated tasks.
        db.execute("UPDATE tasks SET accepted_by=? WHERE case_id=?", (team, case))
        return "case accepted"
    if event == "return_receipt":
        if checked:
            accepted = db.execute("""SELECT task FROM tasks WHERE case_id=? AND accepted_by=team
                                     AND accepted_by!=''""", (case,)).fetchall()
            if sorted(t[0] for t in accepted) != sorted(ACTIONS):
                return "waiting for both owners"
            if db.execute("SELECT 1 FROM receipts WHERE case_id=?", (case,)).fetchone():
                return "receipt already recorded"
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (case, row["step"], team))
        return "receipt recorded"
    raise ValueError("Unknown event " + event)


def snapshot(path, step):
    # Read only after the writer closes. Each check uses persisted rows.
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    try:
        meta = dict(db.execute("SELECT * FROM history WHERE step=?", (step,)).fetchone())
        case = meta["case_id"]
        tasks = [dict(r) for r in db.execute(
            "SELECT * FROM tasks WHERE case_id=? ORDER BY row_id", (case,))]
        receipts = [dict(r) for r in db.execute(
            "SELECT * FROM receipts WHERE case_id=? ORDER BY step", (case,))]
    finally:
        db.close()
    for task in tasks:
        task["overdue"] = int(task["status"] == "open" and task["due"] < meta["at"])
    return meta, tasks, receipts


def assess(step, tasks, receipts):
    # Fixed independent expectations for the numbered checkpoints in events.csv.
    evening = "Evening desk"
    cover = "Referrals cover"
    if step <= 8:
        if len(tasks) != 1 or tasks[0]["status"] != "open":
            return False
        t = tasks[0]
        if step == 3:
            return t["accepted_by"] == "Day desk" and t["due"] == "16:10"
        if step == 5:
            return True
        return (t["team"] == evening and t["accepted_by"] == (evening if step >= 7 else "")
                and t["due"] == ("16:30" if step == 8 else "16:10")
                and t["overdue"] == int(step in (6, 7)))
    if step == 11:
        return len(receipts) == 0
    if step == 14:
        return [r["recipient"] for r in receipts] == ["Referring office"]
    if len(tasks) != 2 or {t["task"] for t in tasks} != set(ACTIONS):
        return False
    if step == 12:
        return True
    for t in tasks:
        accepted = step >= 13 or (step == 10 and t["task"] == ACTIONS[0])
        if (t["status"] != "open" or t["team"] != cover or t["due"] != "16:40"
                or t["accepted_by"] != (cover if accepted else "")):
            return False
    return step != 15 or [r["step"] for r in receipts] == [14]


def replay(root, out):
    events = read(root, "events.csv")
    rubric = {int(r["step"]): r["criterion"] for r in read(root, "checks.csv")}
    exports = {"readback.csv": [], "review.csv": [], "history.csv": []}
    results = {}
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for policy in POLICIES:
        path = out / (policy + ".sqlite")
        db = sqlite3.connect(path)
        db.executescript(SCHEMA)
        db.close()
        totals = {}
        for row in events:
            step = int(row["step"])
            db = sqlite3.connect(path)
            try:
                with db:
                    decision = apply(db, row, policy == "checked")
                    db.execute("INSERT INTO history VALUES(?,?,?,?,?)",
                               (step, row["at"], row["case_id"], row["event"], decision))
            finally:
                db.close()
            meta, tasks, receipts = snapshot(path, step)
            record = dict(policy=policy, **meta, receipt_count=len(receipts),
                          last_recipient=receipts[-1]["recipient"] if receipts else "")
            exports["history.csv"].append(record)
            for task in tasks:
                exports["readback.csv"].append({**record, **task})
            if step in rubric:
                ok = assess(step, tasks, receipts)
                exports["review.csv"].append(dict(policy=policy, case_id=meta["case_id"],
                                                 step=step, criterion=rubric[step],
                                                 result="pass" if ok else "fail"))
                counts = totals.setdefault(meta["case_id"], [0, 0])
                counts[0] += int(not ok)
                counts[1] += 1
        results[policy] = totals
    for name, rows in exports.items():
        with (out / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New folder to keep SQLite files and CSVs")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        output = args.output or Path(folder) / "study"
        results = replay(BASE, output)
        for policy, cases in results.items():
            for case, (fails, total) in cases.items():
                print(f"{policy} {case} failed {fails}/{total} checkpoints")
        for name in ("readback.csv", "review.csv", "history.csv"):
            if (output / name).read_bytes() != (BASE / "evidence" / name).read_bytes():
                raise SystemExit(f"Mismatch in {name}")
        print("All three exports match the published CSVs.")


if __name__ == "__main__":
    main()
