"""Verify four committed rows in each scenario. Python standard library only."""
import csv
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import sys


def require(ok, path):
    if not ok:
        raise ValueError(f"Readback mismatch in {path}")


def check(path, expected):
    with (path / 'records.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == len({r['id'] for r in rows}) == 4, path)
    require(len({r['user_id'] for r in rows}) == 1 and rows[0]['user_id'], path)
    slots = Counter(r['start'] for r in rows)
    calls = Counter(r['name'].split('/')[1] for r in rows)
    require((len(slots), len(calls)) == expected, path)
    projection = ['event,call,start']
    for row in rows:
        event, call = row['name'].split('/')
        start = datetime.fromisoformat(row['start'])
        require(start.date().isoformat() == '2027-01-08', path)
        require(datetime.fromisoformat(row['stop']) == start + timedelta(minutes=15), path)
        require(row['attendees'] == row['queued_mail'] == '0', path)
        require(slots[row['start']] == int(row['same_start']), path)
        require(calls[call] == int(row['same_call']), path)
        projection.append(f'{event},{call},{start:%H:%M}')
    output = ('\n'.join(projection) + '\n').encode()
    require(output == (path / 'calendar.csv').read_bytes(), path)
    print(f'{path.name}: 4 rows, {len(slots)} distinct starts, {len(calls)} distinct calls, 0 attendees, 0 queued emails')


root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
check(root / 'baseline', (3, 3))
check(root / 'checked', (4, 4))
