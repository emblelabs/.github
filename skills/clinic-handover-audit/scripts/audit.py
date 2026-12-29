"""Reconcile fictional same-day service commitments with two independent snapshots."""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

AT = "16:00"
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
ID = r"C[0-9]{3}"
FILES = {
    "calls.csv": (("call", ID), ("callback_by", TIME+"|"), ("confirmed_for", TIME+"|")),
    "tasks.csv": (("task", r"T[0-9]{3}"), ("call", ID), ("desk", r"D[0-9]{2}|"),
                  ("accepted_at", TIME+"|"), ("due", TIME+"|"),
                  ("state", "open|closed"), ("contact", "none|failed|reached"),
                  ("reached_at", TIME+"|")),
    "calendar.csv": (("event", r"E[0-9]{3}"), ("call", ID), ("start", TIME)),
}


def read(folder, name):
    src = folder / name
    if src.is_symlink() or not src.is_file():
        raise ValueError(name + " must be a regular file")
    with src.open("rb") as handle:
        data = handle.read(65537)
    if len(data) > 65536 or not data.isascii():
        raise ValueError(name + " needs ASCII text up to 64 KiB")
    schema = FILES[name]
    lines = data.decode("ascii").replace("\r\n", "\n").removesuffix("\n").split("\n")
    if lines[0] != ",".join(k for k, _ in schema):
        raise ValueError(name + " has the wrong headers")
    out = []
    for row, line in enumerate(lines[1:], 2):
        values = line.split(",")
        if len(values) != len(schema) or any(not re.fullmatch(pattern, v)
                                             for (_, pattern), v in zip(schema, values)):
            raise ValueError(f"{name} row {row} has an invalid field")
        item = dict(zip((k for k, _ in schema), values))
        if name == "tasks.csv":
            if max(item["accepted_at"], item["reached_at"]) > AT:
                raise ValueError(f"{name} row {row} records future activity")
            if bool(item["reached_at"]) != (item["contact"] == "reached"):
                raise ValueError(f"{name} row {row} has inconsistent contact fields")
        out.append(item)
    return out


def audit(folder):
    calls, tasks, calendar = [read(folder, name) for name in FILES]
    source = {c["call"]: c for c in calls}
    if not calls or len(calls) != len(source):
        raise ValueError("calls.csv needs one row per call and at least one call")
    flags = []
    counts = Counter(t["call"] for t in tasks)
    bookings = Counter(e["call"] for e in calendar)
    times = Counter(e["start"] for e in calendar)
    task_ids = Counter(t["task"] for t in tasks)
    event_ids = Counter(e["event"] for e in calendar)
    for call, c in source.items():
        for expected, actual, noun in ((c["callback_by"], counts[call], "task"),
                                      (c["confirmed_for"], bookings[call], "event")):
            if expected and not actual:
                flags.append((call, "", "missing_" + noun))
            if actual > 1:
                flags.append((call, "", "multiple_" + noun + "s"))
    for t in tasks:
        call, code = t["call"], t["task"]
        def flag(reason):
            flags.append((call, code, reason))
        if task_ids[code] > 1:
            flag("reused_task_id")
        if call not in source:
            flag("orphan_task")
            continue
        due = source[call]["callback_by"]
        if not due:
            flag("unpromised_task")
            continue
        if not t["desk"] or not t["accepted_at"]:
            flag("no_accepted_owner")
        elif t["accepted_at"] > due:
            flag("accepted_late")
        if t["due"] != due:
            flag("due_mismatch")
        if t["contact"] == "reached":
            if t["reached_at"] > due:
                flag("reached_late")
            if t["accepted_at"] > t["reached_at"]:
                flag("accepted_after_contact")
            if t["state"] != "closed":
                flag("still_open_after_contact")
        else:
            if t["state"] == "closed":
                flag("closed_after_failure" if t["contact"]=="failed" else "closed_without_contact")
            if due < AT:
                flag("overdue_unreached")
    for e in calendar:
        call, code = e["call"], e["event"]
        if event_ids[code] > 1:
            flags.append((call,code,"reused_event_id"))
        if times[e["start"]] > 1:
            flags.append((call,code,"shared_slot"))
        if call not in source:
            flags.append((call,code,"orphan_event"))
        elif not source[call]["confirmed_for"]:
            flags.append((call,code,"unpromised_event"))
        elif e["start"] != source[call]["confirmed_for"]:
            flags.append((call,code,"wrong_slot"))
    return sorted(flags), len(calls), len(tasks), len(calendar)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Fictional CSV folder only")
    args=parser.parse_args()
    try:
        flags, calls, tasks, events = audit(args.folder)
    except (ValueError, OSError) as err:
        parser.error(str(err) if isinstance(err, ValueError) else "Cannot read one of the three CSVs")
    writer=csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["call", "record", "check"])
    writer.writerows(flags)
    print(f"16:00 snapshot | {calls} calls, {tasks} tasks, {events} calendar rows | "
          f"{len(flags)} flags on {len({r[0] for r in flags})} IDs", file=sys.stderr)


if __name__ == "__main__":
    main()
