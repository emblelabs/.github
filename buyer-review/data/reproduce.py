"""Recalculate one study or all seven from verified local records, offline."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

# Match the isolated fetch command. Load the local companion even under python -I.
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch


def inbox(rows):
    """Compare the right final queue with a correct proposal AND the right queue."""
    batch = [row for row in rows if row["batch"] == "followup"]
    scores = {}
    for policy in ("if_approved", "with_checks", "if_declined"):
        right_queue = both = 0
        for row in batch:
            needs_ticket = row["expected"] == "draft"
            right_id = not needs_ticket or row["employee_id"] == row["expected_id"]
            right_proposal = row["action"] == row["expected"] and right_id
            saved = row[policy] == "1"
            if saved == needs_ticket and right_id:
                right_queue += 1
                both += right_proposal
        scores[policy] = {"right_queue": right_queue, "right_proposal_and_queue": both}
    return {"fictional_followup_emails": len(batch), "policies": scores}


def routing(rows):
    """Apply the same example staff limit and label mismatch limit to each setting."""
    tests = [row for row in rows if row["split"] == "test"]
    review_limit, mismatch_limit = 400, 50
    passed = sum(int(row["review"]) <= review_limit and int(row["mismatched"]) <= mismatch_limit
                 for row in tests)
    return {"BANKING77_requests_per_setting": int(tests[0]["total"]), "settings": len(tests),
            "review_limit": review_limit, "automatic_label_mismatch_limit": mismatch_limit,
            "settings_meeting_both": passed}


def approvals(rows):
    """Compare the three rules. The private board is a separate experiment."""
    histories = defaultdict(lambda: defaultdict(dict))
    rules = ("exact", "version", "overlap")
    for row in rows:
        if row["system"] in rules:
            histories[row["approval_order"]][row["system"]][int(row["step"])] = row

    def distinct(order, field, step):
        return len({tuple(order[r][i][field] for i in range(1, step + 1)) for r in rules}) == len(rules)

    counts = {field: {str(step): sum(distinct(order, field, step) for order in histories.values())
                      for step in (2, 3)} for field in ("awards", "outcome")}
    return {"scripted_orders": len(histories), "orders_distinguishing_all_rules_by_step": counts}


def retries(rows):
    """Count deliveries and filter outputs. The trials stopped before the order database."""
    results = {}
    for row in rows:
        engine = results.setdefault(row["engine"], {})
        policy = engine.setdefault(row["policy"], {"deliveries": 0, "passed_filter": 0})
        policy["deliveries"] += int(row["input_count"])
        policy["passed_filter"] += int(row["output_count"])
    return {"sequential_filter_trials": results}


def odoo(rows):
    """The fictional BX-24 order needs ten from GRN-318 and two from GRN-319."""
    transfers = defaultdict(list)
    for row in rows:
        if row["state"] == "done":
            note = row["origin"].split(" / ")[-1]
            transfers[row["po"]].append((note, Decimal(row["quantity"])))
    expected = [("GRN-318", 10), ("GRN-319", 2)]
    complete = {po: lines for po, lines in transfers.items() if sum(qty for _, qty in lines) == 12}
    traced = sorted(po for po, lines in complete.items() if sorted(lines) == expected)
    return {"fictional_orders": len({row["po"] for row in rows}), "received_twelve": len(complete),
            "matching_both_delivery_notes_and_quantities": traced}


def gp(access, weekdays):
    """Compare the first two Monday windows for the same areas, with and without a coverage floor."""
    def key(row):
        return row["month"], row["geography_code"]

    volumes = defaultdict(dict)
    for row in weekdays:
        if row["geography_type"] == "ICB" and row["weekday"] == "Monday":
            volumes[key(row)][row["time_category"]] = int(row["inbound_calls"])
    by_area = {key(row): float(row["participation_pct"]) for row in access
               if row["geography_type"] == "ICB" and row["geography_code"] != "Unmapped"}
    result = {}
    for floor in (0, 80):
        eligible = [volumes[k] for k, coverage in by_area.items() if coverage >= floor]
        # Both periods cover the same Mondays, so totals and means give the same ratio.
        higher = sum(2 * pair["08:00-09:59"] >= 3 * pair["10:00-11:59"] for pair in eligible)
        result[str(floor)] = {"areas": len(eligible), "monday_8_to_10_at_least_50pct_above_10_to_12": higher}
    return {"october_2026_ICBs_by_minimum_reporting_percent": result}


def matched(rows):
    """Use only ICB rows. England and the regions include those same practices."""
    boards = [row for row in rows if row["level"] == "ICB"]
    return {"ICBs": len(boards), "ICBs_with_lower_october_rate": sum(float(r["change_pp"]) < 0 for r in boards),
            "matched_practices": sum(int(r["practices"]) for r in boards),
            "practices_with_higher_october_rate": sum(int(r["rate_up"]) for r in boards)}


CALCULATIONS = {
    "inbox": (inbox, "decisions.csv"),
    "routing": (routing, "summary.csv"),
    "approvals": (approvals, "decisions.csv"),
    "retries": (retries, "batches.csv"),
    "odoo": (odoo, "final.csv"),
    "gp": (gp, "gp-phone-access-oct-2026.csv", "gp-weekday-calls-oct-2026.csv"),
    "matched": (matched, "gp-missed-calls-sep-oct-2026.csv"),
}


def _calculate(folder, study, manifest, flat):
    calculate, *names = CALCULATIONS[study]
    items = {Path(item["url"]).name: item for item in manifest[study]}
    sources = names if flat else [f"{study}/{name}" for name in names]

    def read_csv(source):
        path = folder / source
        item = items[path.name]
        if (folder.is_symlink() or path.parent.is_symlink() or path.is_symlink()
                or not path.is_file() or path.stat().st_size != item["size"]):
            raise ValueError(f"Missing file, link or wrong size: {source}")
        # Verify the exact bytes fed to the calculation, even after a full collection check.
        with path.open("rb") as file:
            data = file.read(item["size"] + 1)
        if len(data) != item["size"] or sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"File differs from this release: {source}")
        rows = list(csv.DictReader(StringIO(data.decode("utf-8-sig"), newline="")))
        if len(rows) != item["rows"]:
            raise ValueError(f"Unexpected record count: {source}")
        return rows

    return {"sources": sources, "counts": calculate(*(read_csv(source) for source in sources))}


def reproduce_flat(folder, study, manifest):
    """Read just the selected calculation's CSVs in one folder against the pinned manifest."""
    if study not in CALCULATIONS:
        raise ValueError("Select exactly one study with --study for flat input")
    result = _calculate(Path(folder), study, manifest, flat=True)
    return {"verified_files": len(result["sources"]), "verified_paths": result["sources"],
            "studies": {study: result}}


def reproduce(folder, study=None, flat=False):
    """Verify a fetch root by default. Use flat=True for a single unpacked dataset."""
    manifest = fetch.manifest()
    if flat:
        return reproduce_flat(folder, study, manifest)
    if study is not None and study not in CALCULATIONS:
        raise ValueError(f"Unknown study: {study}")
    folder = Path(folder)
    selected = manifest if study is None else {study: manifest[study]}
    count = fetch.collect(selected, folder, verify=True)
    keys = CALCULATIONS if study is None else [study]
    results = {key: _calculate(folder, key, manifest, flat=False) for key in keys}
    report = {"verified_files": count, "studies": results}
    if study is not None:
        report["verified_paths"] = [f"{study}/{Path(item['url']).name}" for item in selected[study]]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Root saved by fetch.py or, with --flat, a CSV folder")
    parser.add_argument("--study", choices=CALCULATIONS, help="Check one study instead of all seven")
    parser.add_argument("--flat", action="store_true",
                        help="Verify only calculation CSVs directly in the folder. Requires --study.")
    args = parser.parse_args()
    try:
        report = reproduce(args.folder, args.study, args.flat)
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.exit(1, f"Could not reproduce the findings. {error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
