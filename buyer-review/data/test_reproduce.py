"""Offline examples for the calculations and the file integrity gate."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fetch
import reproduce


class ReproduceTests(unittest.TestCase):
    def test_isolated_cli_resolves_companion_from_another_directory(self):
        with TemporaryDirectory() as cwd:
            proc = subprocess.run([sys.executable, "-I", "-B", str(Path(reproduce.__file__).resolve()), cwd],
                                  cwd=cwd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Missing file", proc.stderr)
            self.assertEqual(proc.stdout, "")

    def test_missing_or_edited_collection_gives_no_result(self):
        with TemporaryDirectory() as name, patch.object(fetch, "download") as network:
            folder = Path(name)
            with self.assertRaisesRegex(ValueError, "Missing file"):
                reproduce.reproduce(folder)
            for study, items in fetch.manifest().items():
                (folder / study).mkdir()
                for item in items:
                    target = folder / study / Path(item["url"]).name
                    target.write_bytes(b"x" * item["size"])
            with self.assertRaisesRegex(ValueError, "differs"):
                reproduce.reproduce(folder)
            network.assert_not_called()

    def test_scoring_wrong_person_and_missing_draft(self):
        row = dict(batch="followup", expected="draft", action="draft", employee_id="A",
                   expected_id="B", if_approved="1", with_checks="0", if_declined="0")
        skip = dict(row, expected="skip", expected_id="")
        scores = reproduce.inbox([row, skip, dict(row, batch="initial")])
        self.assertEqual(scores["fictional_followup_emails"], 2)
        self.assertEqual(scores["policies"]["if_approved"]["right_queue"], 0)
        self.assertEqual(scores["policies"]["with_checks"],
                         {"right_queue": 1, "right_proposal_and_queue": 0})

    def test_limits_apply_together_without_adding_overlapping_splits(self):
        row = dict(split="test", total="900", review="400", mismatched="50")
        scores = reproduce.routing([row, dict(row, split="calibration"), dict(row, review="401"),
                                    dict(row, mismatched="51")])
        self.assertEqual((scores["settings"], scores["settings_meeting_both"]), (3, 1))

    def test_two_rules_meet_again_on_step_three(self):
        rows = [dict(system=rule, step=str(i), approval_order="ABCW", awards=award, outcome="ok")
                for rule, history in (("exact", "ABB"), ("version", "AAA"), ("overlap", "AAB"))
                for i, award in enumerate(history, 1)]
        counts = reproduce.approvals(rows[::-1])
        self.assertEqual(counts["orders_distinguishing_all_rules_by_step"]["awards"], {"2": 0, "3": 1})

    def test_identical_awards_can_require_different_responses(self):
        rows = []
        for system, award, outcome in (("exact", "AW", "assigned"), ("version", "A", "review again"),
                                       ("overlap", "A", "conflict")):
            for step, pair in enumerate([("A", "assigned"), (award, outcome), (award, outcome)], 1):
                rows.append(dict(system=system, step=str(step), approval_order="AWCB",
                                 awards=pair[0], outcome=pair[1]))
        counts = reproduce.approvals(rows)["orders_distinguishing_all_rules_by_step"]
        self.assertEqual(counts["awards"]["2"], 0)
        self.assertEqual(counts["outcome"]["2"], 1)

    def test_retries_stay_with_their_own_engine_and_policy(self):
        row = dict(engine="A", policy="batch_only", input_count="2", output_count="1")
        result = reproduce.retries([row, row, dict(row, engine="B"), dict(row, policy="with_history")])
        counts = result["sequential_filter_trials"]
        self.assertEqual(counts["A"]["batch_only"], {"deliveries": 4, "passed_filter": 2})
        self.assertEqual(counts["B"]["batch_only"]["passed_filter"], 1)
        self.assertEqual(counts["A"]["with_history"]["deliveries"], 2)

    def test_repeated_delivery_and_pending_transfer(self):
        start = dict(po="A", state="done", quantity="10", origin="A / GRN-318")
        result = reproduce.odoo([start, dict(start, quantity="2"),
                                 dict(start, quantity="2", state="assigned", origin="A / GRN-319")])
        self.assertEqual(result["received_twelve"], 1)
        self.assertEqual(result["matching_both_delivery_notes_and_quantities"], [])

    def test_inclusive_coverage_and_monday_boundary(self):
        area = dict(month="2026-10", geography_type="ICB", geography_code="X", participation_pct="80")
        early = dict(area, weekday="Monday", time_category="08:00-09:59", inbound_calls="15")
        late = dict(early, time_category="10:00-11:59", inbound_calls="10")
        result = reproduce.gp([area, dict(area, geography_code="Unmapped", participation_pct="")],
                              [early, late, dict(early, weekday="Tuesday", inbound_calls="1")])
        result = result["october_2026_ICBs_by_minimum_reporting_percent"]
        self.assertEqual(result["80"], {"areas": 1, "monday_8_to_10_at_least_50pct_above_10_to_12": 1})

    def test_no_double_counting_across_levels(self):
        area = dict(level="ICB", change_pp="-0.1", practices="80", rate_up="19")
        result = reproduce.matched([area, dict(area, level="England"), dict(area, level="Region")])
        self.assertEqual(result["matched_practices"], 80)
        self.assertEqual(result["practices_with_higher_october_rate"], 19)


class SingleStudyTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "inbox"
        self.folder.mkdir()
        self.csv = self.folder / "decisions.csv"
        data = (b"batch,action,employee_id,expected,expected_id,if_approved,with_checks,if_declined\n"
                b"followup,draft,E-102,clarify,,0,0,0\n")
        self.csv.write_bytes(data)
        self.manifest = fetch.manifest()

        def pin(study, name, contents):
            item = next(item for item in self.manifest[study] if Path(item["url"]).name == name)
            item.update(size=len(contents), sha256=sha256(contents).hexdigest(), rows=1)

        pin("inbox", "decisions.csv", data)
        pin("inbox", "requests.csv", b"request\nexample\n")
        # Another study's file shares the name and length but has different bytes.
        pin("approvals", "decisions.csv", data.replace(b"E-102", b"E-103"))
        for mock in (patch.object(fetch, "manifest", return_value=self.manifest),
                     patch.object(fetch, "download", side_effect=AssertionError("Unexpected download"))):
            mock.start()
            self.addCleanup(mock.stop)

    def test_fetch_root_requires_the_whole_selected_study(self):
        with self.assertRaisesRegex(ValueError, "requests.csv"):
            reproduce.reproduce(self.root, study="inbox")
        (self.folder / "requests.csv").write_bytes(b"request\nexample\n")
        report = reproduce.reproduce(self.root, study="inbox")
        self.assertEqual(report["verified_files"], 2)
        self.assertCountEqual(report["verified_paths"], ["inbox/requests.csv", "inbox/decisions.csv"])
        self.assertEqual(list(report["studies"]), ["inbox"])
        self.assertEqual(report["studies"]["inbox"]["sources"], ["inbox/decisions.csv"])
        with self.assertRaisesRegex(ValueError, "Missing file"):
            reproduce.reproduce(self.root)

    def test_flat_checks_only_named_calculation_inputs(self):
        (self.folder / "requests.csv").write_bytes(b"unused")
        report = reproduce.reproduce(self.folder, study="inbox", flat=True)
        self.assertEqual(report["verified_files"], 1)
        self.assertEqual(report["verified_paths"], ["decisions.csv"])
        self.assertEqual(report["studies"]["inbox"]["sources"], ["decisions.csv"])
        self.assertEqual(report["studies"]["inbox"]["counts"]["policies"]["if_approved"],
                         {"right_queue": 1, "right_proposal_and_queue": 0})

    def test_flat_requires_explicit_study_and_checks_for_filename_collision(self):
        with self.assertRaisesRegex(ValueError, "--study"):
            reproduce.reproduce(self.folder, flat=True)
        with self.assertRaisesRegex(ValueError, "differs"):
            reproduce.reproduce(self.folder, study="approvals", flat=True)
        with self.assertRaisesRegex(ValueError, "Unknown study"):
            reproduce.reproduce(self.root, study="../inbox")
        with self.assertRaisesRegex(ValueError, "Missing file"):
            reproduce.reproduce(self.root, study="inbox", flat=True)

    def test_flat_refuses_links_and_changed_files(self):
        alias = self.root / "linked"
        alias.symlink_to(self.folder, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "link"):
            reproduce.reproduce(alias, study="inbox", flat=True)
        original = self.csv.rename(self.folder / "original.csv")
        self.csv.symlink_to(original)
        with self.assertRaisesRegex(ValueError, "link"):
            reproduce.reproduce(self.folder, study="inbox", flat=True)
        self.csv.unlink()
        self.csv.write_bytes(original.read_bytes().replace(b"E-102", b"E-103"))
        with self.assertRaisesRegex(ValueError, "differs"):
            reproduce.reproduce(self.folder, study="inbox", flat=True)
        self.csv.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "size"):
            reproduce.reproduce(self.folder, study="inbox", flat=True)

    def test_flat_checks_record_count(self):
        for item in self.manifest["inbox"]:
            item["rows"] = 2
        with self.assertRaisesRegex(ValueError, "record count"):
            reproduce.reproduce(self.folder, study="inbox", flat=True)
