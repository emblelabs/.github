import io
import unittest
from coverage import COLUMNS, HERE, evaluate

A, B, C = "a"*64, "b"*64, "c"*64


def records(*rows):
    return io.StringIO(",".join(COLUMNS) + "\n" + "\n".join(rows))


class Coverage(unittest.TestCase):
    def test_one_overlooked_change_among_matching_files(self):
        trial = evaluate(records(f"0,X,js,{A},,",
                                 f"0,Y,js,{B},,",
                                 f"1,X,js,{B},,{B}",
                                 f"1,Y,js,{B},{B},{B}"))[0]
        self.assertEqual((trial["staged"], trial["changed"], trial["both"]), (1, 1, 1))
        self.assertEqual(trial["missing_stage"], [("X", "js")])

    def test_renames_and_unchanged_files(self):
        trial = evaluate(records(f"0,X,js,{A},,", f"0,Y,js,{B},,",
                                 f"1,Z,js,{A},{A},", f"1,Y,js,{B},,"))[0]
        self.assertEqual((trial["new"], trial["removed"], trial["changed"]), (1, 1, 1))
        self.assertEqual(trial["missing_public"], [("Z", "js")])

    def test_bad_data_stops_scoring(self):
        for row in (f"1,X,js,{A},{C},", f"1,X,js,{A},,{C}",
                    f"1,X,js,{A},,\n1,X,js,{B},,", "1,X,js,1,,", f"2,X,js,{A},,",
                    f"1,X,txt,{A},,", f"1,X,js,{A},,,extra"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                evaluate(records(f"0,X,js,{A},,", row))

    def test_release_record(self):
        with (HERE / "files.csv").open(newline="", encoding="utf8") as stream:
            releases = evaluate(stream)
        self.assertEqual([(r["files"], r["new"], r["removed"], r["changed"], r["staged"],
                           r["published"], r["both"]) for r in releases],
                         [(362,16,15,42,58,123,58), (364,2,0,8,55,125,55),
                          (364,0,0,1,62,126,62), (364,0,0,3,62,126,62), (365,1,0,5,63,127,63)])
        self.assertEqual([len(r["missing_stage"]) for r in releases], [11,0,0,0,0])
        self.assertEqual({kind for _, kind in releases[0]["missing_stage"]}, {"js"})
        self.assertFalse(any(r["missing_public"] for r in releases))
