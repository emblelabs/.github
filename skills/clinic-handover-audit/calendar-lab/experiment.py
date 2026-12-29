"""Run inside the Odoo 19 shell from replay.sh, using fictional rows only."""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

HASHES = {
    'emble_calendar': '0454c11cc047093824518785f5a8ab5fcae38a2aa7a70b06667dfc2004f398d9',
    'emble_checked': '33c30625d33ceef9840cd83b71021824e81f6b48b1a9fa4165d5c2d24f78cfa0',
}
QUIET = dict(tracking_disable=True, mail_create_nolog=True, mail_create_nosubscribe=True,
             mail_notify_force_send=False, dont_notify=True, no_mail_to_attendees=True,
             skip_contact_description=True, mail_activity_quick_update=True)


def require(ok):
    if not ok:
        raise RuntimeError("Expected a fresh isolated lab and a pinned fictional fixture.")


def replay(db):
    db.cr.execute("SELECT current_database(), current_user, inet_server_addr(), current_setting('listen_addresses')")
    database, user, addr, listen = db.cr.fetchone()
    require(database in HASHES and (user, addr, listen) == ('emble_lab', None, ''))
    fixture = Path('input.csv').read_bytes()
    require(sha256(fixture).hexdigest() == HASHES[database])
    def counts():
        db.flush_all()
        db.cr.execute("SELECT (SELECT count(*) FROM calendar_event), (SELECT count(*) FROM calendar_attendee), (SELECT count(*) FROM mail_mail)")
        return db.cr.fetchone()
    require(counts() == (0, 0, 0))
    for row in csv.DictReader(fixture.decode('ascii').splitlines()):
        start = datetime.strptime('2027-01-08 ' + row['start'], '%Y-%m-%d %H:%M')
        event = db['calendar.event'].create({
            'name': row['event'] + '/' + row['call'],
            'start': start, 'stop': start + timedelta(minutes=15),
            'user_id': db.uid, 'partner_ids': [(6, 0, [])], 'alarm_ids': [(6, 0, [])],
        })
        require(not event.partner_ids and not event.attendee_ids and not event.alarm_ids)
    require(counts() == (4, 0, 0))
    db.cr.commit()


replay(env(context={**env.context, **QUIET}))
