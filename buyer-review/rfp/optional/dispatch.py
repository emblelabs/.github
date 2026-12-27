"""Exercise four deliberate design choices with fictional visits in memory.
Python 3.10+, standard library. Writes one CSV to stdout, never sends messages."""
import csv
from pathlib import Path
import sqlite3
import sys

FILES = Path(__file__).resolve().parents[1] / 'supplier'
RULES = ('by-id', 'last-for-customer', 'old-reminder', 'reopen')


def run(rule):
    if rule not in RULES:
        raise ValueError('Unknown rule')
    db = sqlite3.connect(':memory:')
    try:
        db.executescript("""
        CREATE TABLE visit (id TEXT PRIMARY KEY, client TEXT, appointment TEXT);
        CREATE TABLE reminder (id TEXT PRIMARY KEY, appointment TEXT);
        CREATE TABLE done (request TEXT PRIMARY KEY);
        """)
        with (FILES / 'start.csv').open(newline='', encoding='utf-8') as f:
            for v in csv.DictReader(f):
                key, when = v['visit_id'], v['appointment_utc']
                db.execute('INSERT INTO visit VALUES (?,?,?)', (key, v['customer_id'], when))
                db.execute('INSERT INTO reminder VALUES (?,?)', (key, when))
        snapshots = []
        with (FILES / 'requests.csv').open(newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                step, event, client, key, action, when = (r[k] for k in ('step','request_id','customer_id','visit_id','action','appointment_utc'))
                with db:
                    new = db.execute('INSERT OR IGNORE INTO done VALUES (?)', (event,)).rowcount
                    if new or rule == 'reopen':
                        if action == 'move':
                            db.execute('INSERT OR REPLACE INTO visit VALUES (?,?,?)', (key, client, when))
                            if rule != 'old-reminder':
                                db.execute('INSERT OR REPLACE INTO reminder VALUES (?,?)', (key, when))
                        elif action == 'cancel':
                            if rule == 'last-for-customer':
                                key, = db.execute('SELECT id FROM visit WHERE client=? ORDER BY appointment DESC, id LIMIT 1', (client,)).fetchone()
                            db.execute('DELETE FROM visit WHERE id=?', (key,))
                            db.execute('DELETE FROM reminder WHERE id=?', (key,))
                        else:
                            raise ValueError('Unexpected action')
                for table in ('visit', 'reminder'):
                    rows = db.execute('SELECT id, appointment FROM '+table+' ORDER BY id').fetchall()
                    snapshots.extend((step, table, *row) for row in rows or [('EMPTY','')])
        return snapshots
    finally:
        db.close()


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in RULES:
        sys.exit('Choose one of ' + ', '.join(RULES))
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['step','type','visit_id','appointment_utc'])
    out.writerows(run(sys.argv[1]))
