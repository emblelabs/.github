"""Independently score the two seed-44 visits and enumerate every short review."""
import csv
from itertools import combinations, product
from pathlib import Path
import unittest

import cutoff


CASES = ('case-1', 'case-2')
LISTS = tuple(product(CASES, 'ABC', ('visit', 'reminder')))
ORIGINAL = {'last-for-customer', 'old-reminder', 'reopen'}
EXTRA = {'first-for-customer', 'late-cleanup'}
RULES = ORIGINAL | EXTRA | {'by-id'}


def key(row):
    return (row['case'], row['step'], row['type']), row['rule']


def record(visit, hour):
    return f'{visit} 2030-07-29T{hour:02d}:00Z'


def reference(case, step, kind, rule):
    """Construct each list from the fixture, without using the workflow or scorer."""
    if case == 'case-1':
        original, moved, other = record('V9879', 8), record('V9879', 9), record('V2911', 15)
    else:
        original, moved, other = record('V2911', 15), record('V2911', 16), record('V9879', 8)
    if step == 'A':
        return [other, original if rule == 'old-reminder' and kind == 'reminder' else moved]
    if rule == ('last-for-customer' if case == 'case-1' else 'first-for-customer'):
        return [moved]
    if (rule == 'late-cleanup' and step == 'B' and kind == 'reminder') or (
            rule == 'reopen' and step == 'C'):
        return [other, moved]
    return [other]


class CutoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cutoff.experiment(seed=44)

    def test_complete_export_and_original_runs(self):
        with Path(__file__).with_name('paired.csv').open(newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            original = {key(row): row for row in reader}
            fields = set(reader.fieldnames)
        self.assertEqual(len(original), 48)
        self.assertIsInstance(self.rows, list)
        self.assertEqual(len(self.rows), 72)
        for row in self.rows:
            self.assertIsInstance(row, dict)
            self.assertEqual(set(row), fields)
            self.assertTrue(all(isinstance(value, str) for value in row.values()))
            self.assertEqual(row['seed'], '44')
            self.assertEqual(row['target'], {'case-1': 'earlier', 'case-2': 'later'}[row['case']])
        self.assertCountEqual(map(key, self.rows), product(LISTS, RULES))
        self.assertEqual({key(r): r for r in self.rows if r['rule'] not in EXTRA}, original)

    def test_visits_reminders_and_verdicts(self):
        for row in self.rows:
            item, rule = key(row)
            with self.subTest(item=item, rule=rule):
                expected = sorted(reference(*item, 'by-id'))
                observed = sorted(reference(*item, rule))
                self.assertEqual(row['expected'], ' | '.join(expected))
                self.assertEqual(row['observed'], ' | '.join(observed))
                self.assertEqual(row['count_matched'], '1' if len(expected) == len(observed) else '0')
                self.assertEqual(row['verdict'], 'MATCH' if expected == observed else 'FAIL')

    def test_short_reviews(self):
        # Count actual discrepancies in the exported records, independently of verdicts.
        caught = {item: set() for item in LISTS}
        for row in self.rows:
            if row['expected'] != row['observed']:
                item, rule = key(row)
                caught[item].add(rule)

        def coverage(selection):
            return set().union(*(caught[item] for item in selection))

        pairs = list(combinations(LISTS, 2))
        self.assertEqual(len(pairs), 66)
        winners = [p for p in pairs if ORIGINAL <= coverage(p)]
        self.assertEqual(len(winners), 4)
        self.assertEqual({frozenset(p) for p in winners}, {
            frozenset(((case, 'A', 'reminder'), ('case-1', 'C', kind)))
            for case, kind in product(CASES, ('visit', 'reminder'))
        })
        for pair in winners:
            self.assertEqual(coverage(pair), ORIGINAL)
        triples = list(combinations(LISTS, 3))
        self.assertEqual(len(triples), 220)
        complete = [t for t in triples if coverage(t) == ORIGINAL | EXTRA]
        self.assertEqual(len(complete), 8)
        self.assertEqual({frozenset(t) for t in complete}, {
            frozenset(((case, 'A', 'reminder'), (b, 'B', 'reminder'), (c, 'C', kind)))
            for case, b, c, kind in product(CASES, CASES, CASES, ('visit', 'reminder')) if b != c
        })


if __name__ == '__main__':
    unittest.main()
