"""Run from any folder with python3 -B path/to/test_recovery.py."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2] / "skills" / "ai-agent-supplier-test"
sys.path.insert(0, str(SKILL / "scripts"))
import recovery as r

BATCH = ["A09", "B11", "C12"]


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def test_comparison(self):
        self.assertEqual(r.FIXTURE.read_bytes(), (HERE.parent / "observations.csv").read_bytes())
        runs = list(r.comparison())
        self.assertEqual(len(runs), 36)
        self.assertEqual(len({(a["order"], a["fault"], a["later_C"]) for a in runs}), 36)
        self.assertEqual(r.export(runs), (HERE / "comparison.csv").read_text())
        for a in runs:
            interrupted = a["fault"] != "none" and a["order"].index("B") < a["order"].index("C")
            expect = (10 if a["later_C"] == "present" else "missing") if interrupted else 5
            self.assertEqual(a["original_C_minute"], expect)
            self.assertEqual(a["queued_C_minute"], 5)
            self.assertEqual(a["original_B11_count"], 2 if a["fault"] == "write" else 1)
            self.assertEqual(a["queued_B11_count"], 1)
            self.assertEqual(a["queued_review"], "B11" if a["fault"] == "write" else "none")

    def test_public_crash_table(self):
        self.assertEqual(r.export(list(r.crashes())), (HERE / "crashes.csv").read_text())

    def test_worker_cannot_tell_the_two_apart(self):
        states = []
        for point in ("before", "after"):
            folder = self.path / point
            folder.mkdir()
            r.crash(folder, point)
            with r.connect(folder) as db:
                states.append(list(db.iterdump()))
            self.assertEqual(sum(s == "B11" for s, _, _ in r.history(folder)), int(point == "after"))
            r.poll(folder, 10, BATCH)
            self.assertEqual(r.review(folder), [("B", 2, 1, "B11", "uncertain", "B11")])
            self.assertIn(("C12", 1, 10), r.history(folder))
        self.assertEqual(*states)

    def test_repeated_refusal_cannot_release_another_attempt(self):
        p = self.path
        r.crash(p, "before")
        original = (p, ("B", 2, 1), "B11", "refused", "operator-1", "refusal-1")
        r.reconcile(*original)
        r.poll(p, 10, BATCH, "write")
        with self.assertRaises(ValueError):
            r.reconcile(*original)
        with self.assertRaises(ValueError):
            r.reconcile(p, ("B", 2, 2), *original[2:])
        r.reconcile(p, ("B", 2, 2), "B11", "accepted", "operator-2", "receipt-2")
        r.poll(p, 15, BATCH)
        self.assertEqual([row for row in r.history(p) if row[0] == "B11"], [("B11", 2, 10)])
        with r.connect(p) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM decisions").fetchone()[0], 2)
        self.assertFalse(r.review(p))

    def test_return_to_ten_is_a_new_revision(self):
        for point in ("before", "after"):
            p = self.path / point
            p.mkdir()
            r.crash(p, point)
            r.poll(p, 10, ["A09", "B10", "C12"])
            self.assertEqual(r.review(p), [("B", 2, 1, "B11", "uncertain", "B10")])
            self.assertIn(("B", 3, "B10", "pending", ""), r.jobs(p))
            with self.assertRaises(ValueError):
                r.reconcile(p, ("B", 2, 1), "B11", "refused", "operator-1", "refusal-1")
            self.assertEqual(r.history(p)[-1], ("C12", 1, 10))
            self.assertEqual(sum(s == "B10" for s, _, _ in r.history(p)), 1)

    def test_absent_bookings_and_unrelated_work(self):
        r.crash(self.path, "before")
        r.poll(self.path, 10, ["A09", "D13"])
        self.assertEqual(r.review(self.path), [("B", 2, 1, "B11", "uncertain", "absent"),
                                               ("C", 1, 0, "C12", "check", "absent")])
        with self.assertRaises(ValueError):
            r.reconcile(self.path, ("B", 2, 1), "B11", "refused", "operator", "refusal-1")
        self.assertEqual(r.history(self.path)[-1], ("D13", 1, 10))
        self.assertFalse(any(s == "C12" for s, _, _ in r.history(self.path)))

    def test_unknowns_stay_open(self):
        r.crash(self.path, "before")
        for verdict, who, ref in [("unknown", "operator", "log"), ("refused", "", "ref"),
                                  ("refused", "operator", " ")]:
            with self.assertRaises(ValueError):
                r.reconcile(self.path, ("B", 2, 1), "B11", verdict, who, ref)
        self.assertEqual(len(r.review(self.path)), 1)


if __name__ == "__main__":
    unittest.main()
