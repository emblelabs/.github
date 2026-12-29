"""Recheck saved synthetic records with Python, optionally using the R4 model."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def require(ok, why):
    if not ok:
        raise ValueError(why)


def rows(path):
    with (ROOT / path).open(newline="", encoding="ascii") as f:
        return list(csv.DictReader(f))


def check(data, parse):
    promises = {r["call"]: r["confirmed_for"] for r in rows("source/calls.csv") if r["confirmed_for"]}
    require(len(promises) == 4, "Expected four original times")
    names = ["baseline", "checked", "replaced", "blind", "guarded"]
    require(list(data) == names, "Unexpected scenario")
    summary = rows("evidence/summary.csv")
    require([r["scenario"] for r in summary] == names, "Missing summary")
    snapshots = {}
    for report in summary:
        name = report["scenario"]
        events = {}
        for record in data[name]:
            if parse:
                parse(record)
            require(record["resourceType"] == "Appointment", name)
            event, = record["identifier"]
            require(event["system"] == "https://example.org/appointments", name)
            key = event["value"]
            require(key not in events, "Reused event key")
            call, = record["supportingInformation"]
            require(call["type"] == "Communication" and call["identifier"]["system"] == "https://example.org/calls", name)
            owner = call["identifier"]["value"]
            require(owner in promises, "Unexpected call ID")
            t0, t1 = [datetime.fromisoformat(record[k].replace("Z", "+00:00")) for k in ("start", "end")]
            require(t0.date().isoformat() == "2027-01-08" and t0.tzinfo == t1.tzinfo == timezone.utc, name)
            require(t1 - t0 == timedelta(minutes=15) and t0.second == t0.microsecond == 0, name)
            state = record["status"]
            seat, = record["participant"]
            require(seat["actor"] == {"type": "Location", "identifier": {
                "system": "https://example.org/locations", "value": "room1"}}, name)
            require({"booked": "accepted", "cancelled": "declined"}[state] == seat["status"], name)
            events[key] = (owner, t0.strftime("%H:%M"), state)
        snapshots[name] = events
        if name in ("baseline", "checked"):
            expected = {}
            for r in rows("source/" + name + ".csv"):
                key, owner = r["name"].split("/")
                expected[key] = (owner, r["start"][11:16], "booked")
            require(events == expected, "Odoo readback differs from " + name)
        active = [(call, slot) for call, slot, state in events.values() if state == "booked"]
        calls = Counter(call for call, _ in active)
        times = Counter(slot for _, slot in active)
        matched = sorted(call for call, t in active if calls[call] == times[t] == 1 and promises[call] == t)
        actual = [len(events), len(active), len(events) - len(active), len(calls), len(times), len(matched)]
        require(actual == [int(report[k]) for k in report if k != "scenario"], name + " totals")
        print(name, "exclusive matches", ", ".join(matched))
    booked = snapshots["checked"]
    replacement = dict(booked, R005=booked["E005"])
    cancelled = dict(replacement, E005=("C005", "17:15", "cancelled"))
    require(snapshots["replaced"] == snapshots["guarded"] == cancelled, "Cancellation lost")
    require(snapshots["blind"] == replacement, "Expected stale overwrite")
    return sum(map(len, snapshots.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--r4", action="store_true", help="Also parse each record using fhir.resources 6.1.0")
    args = parser.parse_args()
    parse = None
    if args.r4:
        import fhir.resources
        from fhir.resources.appointment import Appointment
        from importlib.metadata import version
        require(fhir.resources.__fhir_version__ == "4.0.1" and version("fhir.resources") == "6.1.0", "Use the pinned R4 model")
        parse = Appointment.parse_obj
    evidence = json.loads((ROOT / "evidence/appointments.json").read_text(encoding="ascii"))
    count = check(evidence, parse)
    print(count, "snapshot rows verified", "with the Python R4 model" if parse else "with the standard library")
