"""Run with python3 -B test_dispatch.py in the optional directory."""
from collections import Counter
import csv
import io
from pathlib import Path
import unittest
from check import compare, HEADER
from dispatch import run, RULES, FILES


class DispatchTests(unittest.TestCase):
    def test_repeated_payload(self):
        with (FILES / 'requests.csv').open(newline='', encoding='utf-8') as f:
            a,b,c = list(csv.DictReader(f))
        self.assertEqual([x.pop('step') for x in (a,b,c)], ['A','B','C'])
        self.assertEqual(a,c)
        self.assertNotEqual(a['request_id'], b['request_id'])

    def test_records(self):
        expected = {'by-id': (6,6), 'last-for-customer': (6,2), 'old-reminder': (6,5), 'reopen': (4,4)}
        for rule in RULES:
            with self.subTest(rule=rule):
                records = run(rule)
                self.assertEqual(records,run(rule))
                out = io.StringIO()
                writer = csv.writer(out, lineterminator='\n')
                writer.writerow(HEADER)
                writer.writerows(records)
                if rule=='by-id':
                    self.assertEqual(out.getvalue(), Path(__file__).with_name('clean.csv').read_text())
                counts = Counter((step, kind) for step,kind,key,time in records if key != 'EMPTY')
                total_matches = sum(counts[step,k]==n for step,n in zip('ABC',(2,1,1)) for k in ['visit','reminder'])
                checks = compare(io.StringIO(out.getvalue()))
                self.assertEqual(len(checks),6)
                self.assertFalse(any(c.startswith('UNKNOWN') for c in checks))
                self.assertEqual((total_matches, sum(c.startswith('MATCH') for c in checks)), expected[rule])

if __name__=='__main__':
    unittest.main()
