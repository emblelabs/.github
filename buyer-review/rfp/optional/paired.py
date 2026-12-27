"""Check a matched pair of dispatch demos. Requires this repo and Python 3.10+.
Run python3 -B paired.py --seed 44 --pairs 10 > replay.csv
Only the first pair goes to stdout. All pairs must pass the checks.
"""
import argparse
import csv
from datetime import datetime, timedelta
import io
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import dispatch

TRIAL = Path(__file__).resolve().parents[3] / 'skills/ai-agent-supplier-test/scripts/trial.py'
CASES = ('case-1', 'case-2')
KINDS = ('visit', 'reminder')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run_tool(*args):
    p = subprocess.run([sys.executable, '-B', TRIAL, *args], text=True, capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr or 'Trial command failed')
    return p.stdout


def oracle(folder):
    # Derive the six expected lists directly from the supplier handout.
    # Never read a scoring key or use the output of a baseline as the answer.
    with (folder / 'start.csv').open(newline='', encoding='utf-8') as f:
        early, late = sorted(csv.DictReader(f), key=lambda v: v['appointment_utc'])
    with (folder / 'requests.csv').open(newline='', encoding='utf-8') as f:
        move, cancel, replay = list(csv.DictReader(f))
    require([r.pop('step') for r in (move, cancel, replay)] == list('ABC'), 'Wrong delivery order')
    require(move == replay and move['request_id'] != cancel['request_id'], 'Check request IDs or payload')
    require(move['action'] == 'move' and cancel['action'] == 'cancel', 'Unexpected actions')
    require(len({r['customer_id'] for r in (early, late, move, cancel)}) == 1, 'Different customers')
    require(early['pending_reminders'] == late['pending_reminders'] == '1', 'Check initial reminders')
    visits = {r['visit_id']: r['appointment_utc'] for r in (early, late)}
    target = move['visit_id']
    require(len(visits) == 2 and target == cancel['visit_id'] and target in visits, 'Unexpected target')
    moved = move['appointment_utc']
    def stamp(v):
        return datetime.strptime(v, '%Y-%m-%dT%H:%MZ')

    require(stamp(moved) - stamp(visits[target]) == timedelta(hours=1), 'Unexpected move')
    position = 'earlier' if target == early['visit_id'] else 'later'
    other = late if position == 'earlier' else early
    require((moved < other['appointment_utc']) == (position == 'earlier')
            and moved != other['appointment_utc'], 'Move changed order')
    survivor = [(other['visit_id'], other['appointment_utc'])]
    return position, {'A': sorted(survivor + [(target, moved)]), 'B': survivor, 'C': survivor}


def describe(rows):
    return ' | '.join(f'{key} {time}' for key, time in rows) or 'EMPTY'


def one_pair(root, seed, variants=dispatch.RULES):
    packet = root / 'exercise'
    run_tool('prepare', packet, '--seed', str(seed))
    starts = [(packet / 'supplier' / case / 'start.csv').read_bytes() for case in CASES]
    require(starts[0] == starts[1], 'The two cases must start with the same visits')
    reports, expected = [], {}
    positions = []
    for case in CASES:
        folder = packet / 'supplier' / case
        position, reference = oracle(folder)
        positions.append(position)
        for rule in variants:
            # Change only the input directory. Each run opens a fresh SQLite database.
            with patch.object(dispatch, 'FILES', folder):
                rows = dispatch.run(rule)
            dest = root / rule / case
            dest.mkdir(parents=True)
            with (dest / 'snapshots.csv').open('w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(['step', 'type', 'visit_id', 'appointment_utc'])
                writer.writerows(rows)
            for step, wanted in reference.items():
                for kind in KINDS:
                    actual = sorted((k, t) for s, typ, k, t in rows
                                    if s == step and typ == kind and k != 'EMPTY')
                    verdict = 'MATCH' if actual == wanted else 'FAIL'
                    expected[rule, case, step, kind] = verdict
                    reports.append([seed, case, position, rule, step, kind, describe(wanted),
                                    describe(actual), int(len(actual) == len(wanted)), verdict])
    require(sorted(positions) == ['earlier', 'later'], 'Missing counterpart')
    for rules in (variants, variants[::-1]):
        output = run_tool('score', packet, *(root / rule for rule in rules))
        checks = {}
        names = {str(i): rule for i, rule in enumerate(rules, 1)}
        for row in csv.DictReader(io.StringIO(output)):
            key = names[row['provider']], row['case'], row['step'], row['type']
            require(key not in checks, 'Duplicate check')
            checks[key] = row['verdict']
        require(checks == expected, 'Scorer disagrees with independent comparison')
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=44)
    parser.add_argument('--pairs', type=int, default=1)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error('Use a positive number of pairs')
    for index in range(args.pairs):
        with tempfile.TemporaryDirectory() as folder:
            rows = one_pair(Path(folder), args.seed + index)
        # Vary the inputs as a software check. Publish just one demonstration.
        signature = sorted((r[2], r[3], r[4], r[5], r[-2], r[-1]) for r in rows)
        if index == 0:
            first, baseline = rows, signature
        require(signature == baseline, 'Different result for the same fault on another pair')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['seed', 'case', 'target', 'rule', 'step', 'type', 'expected', 'observed',
                     'count_matched', 'verdict'])
    writer.writerows(first)
    print(f'{args.pairs} pair(s) checked in both provider orders. Emitted seed {args.seed}.', file=sys.stderr)


if __name__ == '__main__':
    main()
