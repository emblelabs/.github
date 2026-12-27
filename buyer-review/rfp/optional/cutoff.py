"""Re-run six fictional dispatch rules and enumerate the lists that expose them."""
import argparse
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import dispatch
from paired import one_pair

FIELDS = ('seed', 'case', 'target', 'rule', 'step', 'type', 'expected',
          'observed', 'count_matched', 'verdict')


def experiment(seed=44):
    with TemporaryDirectory() as tmp:
        rows = one_pair(Path(tmp), seed, dispatch.RULES + dispatch.ADDITIONAL_RULES)
    return [dict(zip(FIELDS, map(str, row), strict=True)) for row in rows]


def coverage(rows):
    detected = {}
    for r in rows:
        key = r['target'], r['step'], r['type']
        detected.setdefault(key, set())
        if r['observed'] != r['expected']:
            detected[key].add(r['rule'])
    original = set(dispatch.RULES) - {'by-id'}
    extra = set(dispatch.ADDITIONAL_RULES)
    def hits(subset):
        return set().union(*(detected[k] for k in subset))
    pairs = list(combinations(detected, 2))
    triples = list(combinations(detected, 3))
    original_pass = [s for s in pairs if hits(s) >= original]
    return {
        'pairs': len(pairs),
        'pairs by number of original faults caught': dict(sorted(Counter(
            len(hits(s) & original) for s in pairs).items())),
        'original winning pairs catching either new fault': sum(
            bool(hits(s) & extra) for s in original_pass),
        'pairs catching all five': sum(hits(s) >= (original | extra) for s in pairs),
        'triples': len(triples),
        'triples catching all five': sum(hits(s) >= (original | extra) for s in triples),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=44)
    rows = experiment(parser.parse_args().seed)
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    for key, value in coverage(rows).items():
        print(key, value, file=sys.stderr)
