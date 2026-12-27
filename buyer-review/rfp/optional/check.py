"""Compare six dispatch snapshots locally. Python 3.10+, standard library only."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
import re
import sys

HEADER = ["step", "type", "visit_id", "appointment_utc"]
FORMAT = "%Y-%m-%dT%H:%MZ"
EXPECTED = {
    "A": {"V14": "2030-04-10T10:00Z", "V15": "2030-04-10T14:00Z"},
    "B": {"V15": "2030-04-10T14:00Z"},
    "C": {"V15": "2030-04-10T14:00Z"},
}
TYPES = ("visit", "reminder")


def read_snapshots(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != HEADER:
        raise ValueError("Check the four column headers")
    data = defaultdict(list)
    errors = {}
    for row in rows:
        if len(row) != 4 or row[0] not in EXPECTED or row[1] not in TYPES:
            raise ValueError(f"Check the columns, step and type on line {rows.line_num}")
        step, kind, key, time = row
        group = step, kind
        if key == "EMPTY" and not time:
            data[group].append(None)
            continue
        try:
            if key == "EMPTY" or not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                raise ValueError
            if datetime.strptime(time, FORMAT).strftime(FORMAT) != time:
                raise ValueError
        except ValueError:
            errors[group] = f"check ID and UTC time on line {rows.line_num}"
            continue
        data[group].append((key, time))
    for group, records in data.items():
        if None in records:
            if records != [None]:
                errors[group] = "EMPTY must be the only row"
            data[group] = []
    return data, errors


def compare(stream):
    try:
        data, errors = read_snapshots(stream)
    except (ValueError, csv.Error) as error:
        return [f"UNKNOWN file — {error}"]
    lines = []
    for step, expected in EXPECTED.items():
        for kind in TYPES:
            group = step, kind
            if group in errors or group not in data:
                lines.append(f"UNKNOWN {step} {kind} — {errors.get(group, 'no export')}")
                continue
            records = data[group]
            actual = Counter(records)
            wanted = Counter(expected.items())
            differences = []
            for key, count in sorted(Counter(k for k, _ in records).items()):
                if count > 1:
                    differences.append(f"duplicate ID {key} ({count} rows)")
            for label, diff in (("missing", wanted - actual), ("unexpected", actual - wanted)):
                for key, time in sorted(diff.elements()):
                    differences.append(f"{label} {key} at {time}")
            visits = step, "visit"
            if kind == "reminder" and visits in data and visits not in errors:
                active = {k for k, _ in data[visits]}
                for key in sorted({k for k, _ in records} - active):
                    differences.append(f"orphan reminder for {key}")
            if differences:
                lines.append(f"FAIL {step} {kind} — " + " | ".join(differences))
            else:
                lines.append(f"MATCH {step} {kind}")
    return lines


def main(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as stream:
            lines = compare(stream)
    except OSError:
        lines = ["UNKNOWN file — cannot open or read CSV"]
    print(*lines, sep="\n")
    if any(line.startswith("UNKNOWN") for line in lines):
        return 2
    return int(any(line.startswith("FAIL") for line in lines))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Run python3 -B check.py clean.csv")
    sys.exit(main(sys.argv[1]))
