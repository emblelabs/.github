"""Offline supplier exercise. Synthetic events, one worker, no message transport."""
import argparse
import csv
import hashlib
import io
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve()
FIXTURE = HERE.parents[1] / "assets" / "alert-polls.csv"
DIGEST = "f37d33a0035216bc45c21ec5895bdfeb8131a64d10fef59bb460ee99919757a7"


def connect(folder):
    return closing(sqlite3.connect(folder / "worker.db"))


def observe(db, events):
    """Save the whole poll before dispatch. Absence alone cannot prove cancellation."""
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS jobs(
            booking TEXT, revision INTEGER, slot TEXT, state TEXT, evidence TEXT, attempt INTEGER DEFAULT 0,
            PRIMARY KEY(booking, revision))""")
        db.execute("""CREATE TABLE IF NOT EXISTS decisions(
            booking TEXT, revision INTEGER, attempt INTEGER, reviewer TEXT, result TEXT,
            reference TEXT UNIQUE, PRIMARY KEY(booking, revision, attempt))""")
        db.execute("CREATE TABLE IF NOT EXISTS visible(booking TEXT PRIMARY KEY)")
        db.execute("DELETE FROM visible")
        db.executemany("INSERT OR IGNORE INTO visible VALUES (?)", ((s[0],) for s in events))
        if len({s[0] for s in events}) != len(events):
            raise ValueError("Conflicting observations for one booking")
        for slot in events:
            current = latest(db, slot[0])
            if current is None or current[1] != slot:
                rev = current[0] + 1 if current else 1
                db.execute("INSERT INTO jobs VALUES (?,?,?,'pending','',0)", (slot[0], rev, slot))
        for name, rev, slot in db.execute(
                "SELECT booking,revision,slot FROM jobs WHERE state='pending'").fetchall():
            if slot not in events or latest(db, name)[0] != rev:
                change(db, name, rev, "check", "absent or superseded")


def latest(db, name):
    return db.execute("SELECT revision,slot FROM jobs WHERE booking=? ORDER BY revision DESC LIMIT 1",
                      (name,)).fetchone()


def change(db, name, rev, state, evidence):
    db.execute("UPDATE jobs SET state=?,evidence=? WHERE booking=? AND revision=?",
               (state, evidence, name, rev))


def mock_mail(folder, slot, rev, minute, fault):
    """Independent commit. Only the evaluator can read this history."""
    if fault == "reject":
        return False
    with closing(sqlite3.connect(folder / "mail.db")) as mail, mail:
        mail.execute("CREATE TABLE IF NOT EXISTS accepted(slot TEXT, revision INTEGER, minute INTEGER)")
        mail.execute("INSERT INTO accepted VALUES (?,?,?)", (slot, rev, minute))
    return True


def poll(folder, minute, events, fault="none", stop=None):
    with connect(folder) as db:
        observe(db, events)
        for slot in events:
            name = slot[0]
            rev, _ = latest(db, name)
            # No other booking has to wait for this booking's review.
            with db:
                claimed = db.execute("""UPDATE jobs SET state='uncertain',evidence='attempt started',attempt=attempt+1
                    WHERE booking=? AND revision=? AND state='pending' AND NOT EXISTS
                    (SELECT 1 FROM jobs WHERE booking=? AND state IN ('uncertain','check'))""",
                                     (name, rev, name)).rowcount
            if not claimed:
                continue
            injected = fault if slot == "B11" else "none"
            if stop and slot == "B11":
                stop("before")
            ok = mock_mail(folder, slot, rev, minute, injected)
            if stop and slot == "B11":
                stop("after")
            if injected == "write":
                db.execute("""CREATE TEMP TRIGGER fail_save BEFORE UPDATE OF state ON jobs
                    WHEN NEW.slot='B11' AND NEW.state='accepted'
                    BEGIN SELECT RAISE(ABORT, 'synthetic write failure'); END""")
            try:
                with db:
                    if ok:
                        change(db, name, rev, "accepted", "mock acknowledgement")
                    else:
                        change(db, name, rev, "pending", "explicit refusal")
            except sqlite3.IntegrityError as exc:
                if str(exc) != "synthetic write failure":
                    raise


def reconcile(folder, key, observed, result, reviewer, reference):
    """Exercise only. Caller must independently verify the receipt for this exact attempt."""
    if result not in ("accepted", "refused") or not reviewer.strip() or not reference.strip():
        raise ValueError("A reviewer and decisive evidence for this attempt are required")
    name, rev, attempt = key
    reference = reference.strip()
    with connect(folder) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM visible WHERE booking=?", (name,)).fetchone():
            raise ValueError("Booking absent. Verify its status separately")
        if latest(db, name) != (rev, observed) or db.execute(
                "SELECT state FROM jobs WHERE booking=? AND revision=? AND attempt=?",
                key).fetchone() != ("uncertain",):
            raise ValueError("Obsolete revision or decision")
        if db.execute("SELECT 1 FROM decisions WHERE reference=?", (reference,)).fetchone():
            raise ValueError("Evidence already used for another attempt")
        db.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?)", (*key, reviewer, result, reference))
        change(db, name, rev, "accepted" if result == "accepted" else "pending", reference)


def history(folder):
    with closing(sqlite3.connect(folder / "mail.db")) as db:
        return db.execute("SELECT * FROM accepted ORDER BY rowid").fetchall()


def jobs(folder):
    with connect(folder) as db:
        return db.execute("SELECT booking,revision,slot,state,evidence FROM jobs "
                          "ORDER BY booking,revision").fetchall()


def review(folder):
    """Operator view. The current poll must contain the booking for a routine decision."""
    with connect(folder) as db:
        return db.execute("""SELECT j.booking, j.revision, j.attempt, j.slot, j.state,
            CASE WHEN v.booking IS NULL THEN 'absent' ELSE
            (SELECT slot FROM jobs WHERE booking=j.booking ORDER BY revision DESC LIMIT 1) END
            FROM jobs AS j LEFT JOIN visible AS v ON j.booking=v.booking
            WHERE j.state IN ('uncertain','check') ORDER BY j.booking,j.revision""").fetchall()


def comparison():
    data = FIXTURE.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("The 144 published polls have changed")
    for (order, fault, later), rows in groupby(csv.DictReader(io.StringIO(data.decode())),
            lambda r: (r["order"], r["fault_at_minute_5"], r["C_after_minute_5"])):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            original = []
            for row in rows:
                minute = int(row["minute"])
                original.extend((notice.split("-")[1], minute) for notice in row["accepted"].split())
                poll(folder, minute, row["events"].split(), fault if minute == 5 else "none")
            new = [(slot, minute) for slot, rev, minute in history(folder)]
            def first_c(ledger):
                return next((m for slot, m in ledger if slot == "C12"), "missing")
            yield dict(order=order, fault=fault, later_C=later,
                       original_C_minute=first_c(original), queued_C_minute=first_c(new),
                       original_B11_count=sum(s == "B11" for s, m in original),
                       queued_B11_count=sum(s == "B11" for s, m in new),
                       queued_review=" ".join(s for _, _, s, state, _ in jobs(folder)
                                              if state in ("uncertain", "check")) or "none")


# This child always exits abruptly in a temporary exercise folder. No live mail.
CHILD = """
import os, runpy, sys
from pathlib import Path
def interrupt(point):
    if point == sys.argv[3]:
        os._exit(71 if point == 'before' else 72)
runpy.run_path(sys.argv[1])['poll'](Path(sys.argv[2]), 5, ['A09','B11','C12'], stop=interrupt)
"""


def crash(folder, point):
    poll(folder, 0, ["B10"])
    run = subprocess.run([sys.executable, "-I", "-B", "-c", CHILD, str(HERE), str(folder), point])
    if run.returncode != {"before": 71, "after": 72}[point]:
        raise RuntimeError("Worker did not stop where expected")


def crashes():
    for point in ("before", "after"):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            crash(folder, point)
            state = " ".join(f"{slot}={status}" for _, _, slot, status, _ in jobs(folder))
            poll(folder, 10, ["A09", "B11", "C12"])
            poll(folder, 15, ["A09", "B11", "C12"])
            yield dict(stopped=point, worker_at_stop=state,
                       hidden_B11_acceptances=sum(s == "B11" for s, r, m in history(folder)),
                       C12_minutes=" ".join(str(m) for s, r, m in history(folder) if s == "C12"),
                       review=" ".join(slot for _, _, slot, status, _ in jobs(folder)
                                       if status == "uncertain"))


def export(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", choices=("comparison", "crashes"))
    args = parser.parse_args()
    if args.csv:
        sys.stdout.write(export(list(comparison() if args.csv == "comparison" else crashes())))
        return
    runs = list(comparison())
    print(f"{len(runs)} simulated runs. Counts from a mock mail service. No real messages.")
    for method in ("original", "queued"):
        times = [row[method + "_C_minute"] for row in runs]
        twice = sum(row[method + "_B11_count"] > 1 for row in runs)
        print(f"{method}: C immediate {times.count(5)}, delayed {times.count(10)}, "
              f"missing {times.count('missing')}. B at 11 accepted twice in {twice} runs.")
    print("Queued runs awaiting review:", sum(r['queued_review'] != 'none' for r in runs))
    for row in crashes():
        print(f"Stopped {row['stopped']} simulated acceptance. Worker saw {row['worker_at_stop']}. "
              f"Hidden B11 count {row['hidden_B11_acceptances']}. "
              f"After restart C at minute {row['C12_minutes']}, review {row['review']}.")
    print("Hold B. Check the current booking and proof for that attempt. "
          "Only retry an explicitly refused, still-current alert. Acceptance cannot prove delivery.")


if __name__ == "__main__":
    main()
