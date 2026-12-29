import sqlite3
import tempfile
import unittest
from pathlib import Path
from replay import BASE, replay, read


class AdministrativeReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.out = Path(cls.temp.name) / "case study"
        cls.result = replay(BASE, cls.out)
        cls.rows = read(cls.out, "readback.csv")

    def at(self, step, policy="checked"):
        return [r for r in self.rows if r["step"] == str(step) and r["policy"] == policy]

    def test_same_events(self):
        fields = ("step", "at", "case_id", "event")
        expected = [[r[k] for k in fields] for r in read(BASE, "events.csv")]
        for policy in ("shortcut", "checked"):
            actual = [[r[k] for k in fields] for r in read(self.out, "history.csv")
                      if r["policy"] == policy]
            self.assertEqual(actual, expected)
            self.assertEqual(len(actual), 15)

    def test_failures_are_checkpoints(self):
        self.assertEqual(self.result, {"shortcut": {"C07": [6, 6], "R42": [6, 7]},
                                       "checked": {"C07": [0, 6], "R42": [0, 7]}})

    def test_contact(self):
        for step in (2, 3):
            self.assertEqual(self.at(step)[0]["status"], "open")
            self.assertEqual(self.at(step, "shortcut")[0]["status"], "closed")
        self.assertEqual(self.at(4)[0]["accepted_by"], "")
        self.assertEqual(len(self.at(5)), 1)
        self.assertEqual(len(self.at(5, "shortcut")), 2)

    def test_shift_and_retry(self):
        self.assertEqual(self.at(6)[0]["decision"], "rejected")
        self.assertEqual(self.at(6)[0]["accepted_by"], "")
        self.assertEqual(self.at(7)[0]["accepted_by"], "Evening desk")
        self.assertEqual(self.at(7)[0]["overdue"], "1")
        self.assertEqual(self.at(8)[0]["overdue"], "0")
        self.assertEqual(self.at(8)[0]["due"], "16:30")

    def test_letter(self):
        self.assertEqual([r["accepted_by"] for r in self.at(10)], ["Referrals cover", ""])
        self.assertEqual(self.at(11)[0]["receipt_count"], "0")
        self.assertEqual(self.at(11, "shortcut")[0]["receipt_count"], "1")
        self.assertEqual(self.at(10)[0]["row_id"], self.at(12)[0]["row_id"])
        self.assertEqual(len(self.at(12)), 2)
        self.assertEqual(len(self.at(12, "shortcut")), 4)

    def test_reopened_databases(self):
        for policy, steps in (("checked", [14]), ("shortcut", [11, 14, 15])):
            path = self.out / (policy + ".sqlite")
            db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            try:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(db.execute("SELECT * FROM receipts ORDER BY step").fetchall(),
                                 [("R42", n, "Referring office") for n in steps])
                if policy == "checked":
                    rows = db.execute("SELECT case_id,accepted_by,due,status FROM tasks ORDER BY row_id")
                    self.assertEqual(rows.fetchall(), [("C07", "Evening desk", "16:30", "open"),
                                                       ("R42", "Referrals cover", "16:40", "open"),
                                                       ("R42", "Referrals cover", "16:40", "open")])
            finally:
                db.close()

    def test_reproducibility(self):
        for name in ("history.csv", "review.csv", "readback.csv"):
            self.assertEqual((self.out / name).read_bytes(), (BASE / "evidence" / name).read_bytes())

    def test_refuse_existing_directory(self):
        with self.assertRaises(FileExistsError):
            replay(BASE, self.out)


if __name__ == "__main__":
    unittest.main()
