"""Make or compare paired service-visit demos. Python 3.10+, standard library."""
from collections import Counter, defaultdict
import argparse
import csv
from datetime import date, datetime, timedelta
from io import BytesIO, StringIO
import json
from pathlib import Path
from random import Random
import re
import secrets
import sys
import zipfile

CASES = ('case-1', 'case-2')
TYPES = ('visit', 'reminder')
HEADER = ['step', 'type', 'visit_id', 'appointment_utc']
FORMAT = '%Y-%m-%dT%H:%MZ'
BRIEF = Path(__file__).resolve().parent.parent / 'assets/brief.md'


def encode(rows):
    output = StringIO()
    csv.writer(output, lineterminator='\n').writerows(rows)
    return output.getvalue().encode('utf-8')


def make_cases(seed):
    """The only treatment change is which appointment the request targets."""
    if type(seed) is not int or not 0 <= seed < 2**53:
        raise ValueError('Use a whole seed between 0 and 9007199254740991')
    rng = Random(seed)
    day = date(2030, 1, 1) + timedelta(days=rng.randrange(365))
    customer = f'C{rng.randrange(100, 1000)}'
    ids = [f'V{v}' for v in rng.sample(range(1000, 10000), 2)]
    jobs = rng.sample(['Printer', 'Scanner', 'Projector', 'Monitor', 'Router'], 2)
    hours = [rng.choice([8, 9, 10]), rng.choice([13, 14, 15, 16])]
    start = [[customer, ids[i], jobs[i], f'{day}T{hours[i]:02d}:00Z', 1] for i in range(2)]
    order = rng.sample([0, 1], 2)
    order_of_targets = rng.sample([0, 1], 2)
    files = {'brief.md': BRIEF.read_bytes()}
    reference = {}
    for case, target in zip(CASES, order_of_targets):
        vid, job, keep = ids[target], jobs[target].lower(), jobs[1 - target].lower()
        hour = hours[target] + 1
        when = f'{day}T{hour:02d}:00Z'
        move = [f'M{rng.randrange(10000, 100000)}', customer, vid, 'move', when,
                f'Please move the {job} visit to {hour:02d}:00 UTC on the same day. Keep the {keep} visit as booked.']
        cancel = [f'X{rng.randrange(10000, 100000)}', customer, vid, 'cancel', '',
                  f'We fixed the {job}. Please cancel that visit. We still need the {keep} visit.']
        files[case + '/start.csv'] = encode([
            ['customer_id', 'visit_id', 'job', 'appointment_utc', 'pending_reminders'],
            start[order[0]], start[order[1]]])
        files[case + '/requests.csv'] = encode([
            ['step', 'request_id', 'customer_id', 'visit_id', 'action', 'appointment_utc', 'message'],
            ['A', *move], ['B', *cancel], ['C', *move]])
        files[case + '/snapshots.csv'] = encode([HEADER])
        survivor = (ids[1 - target], start[1 - target][3])
        reference[case] = {'A': [survivor, (vid, when)], 'B': [survivor], 'C': [survivor]}
    return files, reference


def supplier_zip(files):
    # Keep the exact original packet format. The scorer can compare the whole
    # delivery, including member paths and metadata, without opening an input ZIP.
    output = BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        for label, contents in files.items():
            info = zipfile.ZipInfo(label, (2026, 12, 27, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, contents)
    return output.getvalue()


def prepare(folder, seed):
    files, reference = make_cases(seed)
    folder.mkdir()
    for label, contents in files.items():
        dest = folder / 'supplier' / label
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(contents)
    with (folder / 'supplier.zip').open('xb') as archive:
        archive.write(supplier_zip(files))
    (folder / 'evaluator.json').write_text(
        json.dumps({'version': 1, 'seed': seed, 'expected': reference}, indent=2) + '\n', encoding='utf-8')


def recover(folder):
    stored = json.loads((folder / 'evaluator.json').read_text(encoding='utf-8'))
    if not isinstance(stored, dict) or stored.get('version') != 1:
        raise ValueError('Expected an evaluator file for version 1')
    files, reference = make_cases(stored.get('seed'))
    if stored.get('expected') != json.loads(json.dumps(reference)):
        raise ValueError('The evaluator key has changed')
    for label, contents in files.items():
        if (folder / 'supplier' / label).read_bytes() != contents:
            raise ValueError('Restore the original packet. Keep completed replies in separate folders')
    expected = supplier_zip(files)
    packet = folder / 'supplier.zip'
    problem = 'Restore the original supplier.zip and verify which packet each provider received'
    if packet.is_symlink() or not packet.is_file():
        raise ValueError(problem)
    with packet.open('rb') as source:
        if source.read(len(expected) + 1) != expected:
            raise ValueError(problem)
    return reference


def compare(path, reference):
    records, problems = defaultdict(list), {}
    file_error = ''
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 262144:
            raise ValueError
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, strict=True)
            if next(reader, None) != HEADER:
                raise ValueError
            for row in reader:
                if len(row) != 4 or row[0] not in reference or row[1] not in TYPES:
                    raise ValueError
                step, kind, vid, time = row
                group = step, kind
                if vid == 'EMPTY' and not time:
                    records[group].append(None)
                    continue
                try:
                    if not re.fullmatch('V[0-9]{4}', vid) or datetime.strptime(time, FORMAT).strftime(FORMAT) != time:
                        raise ValueError
                except ValueError:
                    problems[group] = f'invalid ID or time on line {reader.line_num}'
                    continue
                records[group].append((vid, time))
    except (OSError, ValueError, csv.Error):
        file_error = 'missing or invalid snapshots.csv'
    for step, wanted in reference.items():
        for kind in TYPES:
            group = step, kind
            rows = records.get(group, [])
            error = file_error or problems.get(group)
            if error or not rows or (None in rows and rows != [None]):
                yield step, kind, 'UNKNOWN', error or ('conflicting EMPTY row' if rows else 'no complete list')
                continue
            expected = Counter(wanted)
            found = Counter(r for r in rows if r)
            differences = []
            for label, delta in [('missing', expected - found), ('unexpected', found - expected)]:
                for (vid, time), count in sorted(delta.items()):
                    differences.append(f'{label} {vid} at {time} x{count}')
            yield step, kind, 'FAIL' if differences else 'MATCH', ' | '.join(differences)


def score(folder, replies, out=sys.stdout, report=sys.stderr):
    reference = recover(folder)
    replies = tuple(replies)
    if len({p.resolve() for p in replies}) != len(replies):
        raise ValueError('Use a separate response folder for each provider')
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['provider', 'case', 'step', 'type', 'verdict', 'detail'])
    complete = True
    for number, root in enumerate(replies, 1):
        counts = Counter()
        for case in CASES:
            for row in compare(root / case / 'snapshots.csv', reference[case]):
                writer.writerow([number, case, *row])
                counts[row[2]] += 1
        if counts['MATCH'] != 12:
            complete = False
            result = 'HOLD'
        else:
            result = 'Check source evidence before accepting'
        print(f"Provider {number} · {counts['MATCH']}/12 matched · {counts['FAIL']} failed · "
              f"{counts['UNKNOWN']} unknown · {result}", file=report)
    return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='command', required=True)
    create = tasks.add_parser('prepare', help='Create a new case folder')
    create.add_argument('folder', type=Path)
    create.add_argument('--seed', type=int, default=None, help='Reuse a fixture for testing')
    check = tasks.add_parser('score', help='Print CSV with 12 checks per supplier, in argument order')
    check.add_argument('--require-match', action='store_true', help='Exit 1 on any FAIL or UNKNOWN')
    check.add_argument('folder', type=Path)
    check.add_argument('replies', type=Path, nargs='+')
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            prepare(args.folder, args.seed if args.seed is not None else secrets.randbits(53))
        else:
            if not score(args.folder, args.replies) and args.require_match:
                sys.exit(1)
    except FileExistsError:
        parser.error('Choose a new, unused folder')
    except OSError:
        parser.error('Check access to the original case folder and skill files')
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
