import contextlib
import io
from pathlib import Path
import unittest

import check

HERE = Path(__file__).parent
CLEAN = (HERE / "clean.csv").read_text(encoding="utf-8")
LAST = "C,reminder,V15,2030-04-10T14:00Z\n"


def run(text):
    return "\n".join(check.compare(io.StringIO(text)))


class Snapshots(unittest.TestCase):
    def test_examples_and_exit_status(self):
        for file, code, message in [
            ("clean.csv", 0, "MATCH C reminder"),
            ("wrong-id.csv", 1, "orphan reminder for V14"),
            ("missing.csv", 2, "UNKNOWN C reminder"),
            ("absent.csv", 2, "UNKNOWN file"),
        ]:
            with self.subTest(file=file), contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(check.main(HERE / file), code)
                self.assertIn(message, output.getvalue())

    def test_order_does_not_matter(self):
        header, *records = CLEAN.splitlines()
        shuffled = "\n".join([header, *reversed(records)])
        self.assertEqual(run(shuffled), run(CLEAN))
        self.assertEqual(run(shuffled).count("MATCH"), 6)

    def test_duplicate_visits_and_reminders(self):
        result = run(CLEAN + LAST + LAST.replace("reminder", "visit").replace("14:00", "13:00"))
        self.assertIn("FAIL C visit — duplicate ID V15", result)
        self.assertIn("FAIL C reminder — duplicate ID V15", result)

    def test_resurrection_even_when_records_agree(self):
        rows = CLEAN.replace("A,", "C,").splitlines()
        result = run(CLEAN + rows[1] + "\n" + rows[3])
        self.assertIn("FAIL C visit — unexpected V14", result)
        self.assertIn("FAIL C reminder — unexpected V14", result)

    def test_wrong_time(self):
        result = run(CLEAN.replace("10:00", "09:00", 1))
        self.assertIn("missing V14 at 2030-04-10T10:00Z", result)
        self.assertIn("unexpected V14 at 2030-04-10T09:00Z", result)

    def test_empty_unavailable_and_conflicting_exports(self):
        empty = "C,reminder,EMPTY,\n"
        self.assertIn("FAIL C reminder — missing V15", run(CLEAN.replace(LAST, empty)))
        self.assertIn("UNKNOWN C reminder", run(CLEAN.replace(LAST, "")))
        self.assertIn("UNKNOWN C reminder", run(CLEAN + empty))
        self.assertIn("UNKNOWN C reminder", run(CLEAN.replace(LAST, empty * 2)))

    def test_invalid_records(self):
        for bad in ["2030-04-31T14:00Z", "2030-04-10T2:00Z", "", "2030-04-10T14:00"]:
            result = run(CLEAN.replace(LAST, f"C,reminder,V15,{bad}\n"))
            self.assertIn("UNKNOWN C reminder", result)
            self.assertEqual(result.count("MATCH"), 5)
        self.assertIn("UNKNOWN C reminder", run(CLEAN + LAST.replace("V15", "")))

    def test_structural_errors(self):
        for bad in ["", CLEAN[1:], CLEAN + "D,visit,EMPTY,", CLEAN + 'B,visit,"foo', CLEAN + LAST.strip() + ","]:
            self.assertTrue(run(bad).startswith("UNKNOWN file"))


if __name__ == "__main__":
    unittest.main()
