"""Compare an alert log with a proposed review step. Python 3.10+. No network."""
from pathlib import Path
import json


def read():
    return json.loads(Path(__file__).with_name("calendar-checks.json").read_text())["cases"]


def key(slot):
    if slot not in ("A","B","C","D"):
        raise ValueError("Unknown synthetic slot")
    return "second" if slot == "D" else "first"


def step(calendar, fault, saved, pending):
    """An optional review list sits outside the mail step. Simulate one check."""
    if fault not in (None, "reject", "write fails"):
        raise ValueError("Unknown condition")
    attempted, accepted = [], []
    for slot in calendar:
        record = key(slot)
        if pending is not None and record in pending:
            continue  # Keep this record visible to the operator until reconciled.
        if saved.get(record) == slot:
            continue
        if pending is not None:
            pending[record] = slot
        attempted.append(slot)
        if fault == "reject":
            break
        accepted.append(slot)
        if fault == "write fails":
            break
        saved[record] = slot
        if pending is not None:
            del pending[record]
    return {"attempts": attempted, "accepted": accepted,
            "saved": [saved[k] for k in ("first", "second") if k in saved]}


def compare(case):
    baseline, alternative, pending = {}, {}, {}
    rows = []
    for check in case["checks"]:
        events, fault = check["calendar"], check["fault"]
        observed = step(events, fault, baseline, None)
        if any(check[k] != v for k,v in observed.items()):
            raise ValueError(f"Baseline mismatch in {case['name']} at minute {check['minute']}")
        proposed = step(events, fault, alternative, pending)
        current = {key(slot): slot for slot in events}
        review = [(k, pending[k], current.get(k, "absent")) for k in pending]
        rows.append({"minute":check["minute"], "accepted":check["accepted"],
                     "accepted_with_review":proposed["accepted"], "check_manually":review})
    return rows


if __name__ == "__main__":
    for n, case in enumerate(read(), 1):
        print(f"{n}. {case['name']}")
        for row in compare(case):
            print(row)
