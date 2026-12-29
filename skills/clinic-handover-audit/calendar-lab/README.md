# Four appointments saved. Which caller lost a slot?

A count of four would pass both calendars. In the [first database](baseline/records.csv), E005 and E006 share 17:30. The 17:45 slot looks occupied, but it holds a second appointment for C006. The [original promises](../examples/calls.csv) put C005 at 17:15 and C007 at 17:45.

Ask a supplier to show **the stored start and the original call ID together** after saving. Reconcile in both directions. Every confirmed call should lead to one matching event, and each occupied slot should trace to the right call.

| Independent fixture | Saved rows | Distinct starts | Distinct call IDs | Export for the handover audit |
| --- | ---: | ---: | ---: | --- |
| [Baseline](baseline/records.csv) | 4 | 3 | 3 | [calendar.csv](baseline/calendar.csv) |
| [Checked](checked/records.csv) | 4 | 4 | 4 | [calendar.csv](checked/calendar.csv) |

## Verify the saved results offline

From this folder in the [full exercise](../README.md), use Python 3.9+ and Bash.

```sh
python3 -B check.py
bash audit-export.sh
```

The first command independently counts starts and call IDs from the saved rows and checks duration, attendee and queue counts, and both exports. The second combines the exports with the corresponding fictional desk tasks and calls, then runs the handover audit. The baseline produces six calendar flags and seven task flags. The checked fixture produces zero flags. Several flags describe the same problem.

## Repeat the database experiment

We ran Odoo Community [19.0 at 8cbf398](https://github.com/odoo/odoo/tree/8cbf39884b28b9f362c815fbfba4ff26229cde2f) with Python 3.12.14 and PostgreSQL 16.14. Use a local Odoo source checkout, a Python environment with its dependencies and the PostgreSQL command-line tools on PATH. Run as an ordinary local user.

```sh
export ODOO=/absolute/path/to/odoo
export PYTHON=/absolute/path/to/venv/bin/python
bash replay.sh
```

The launcher creates a private temporary PostgreSQL cluster with a Unix socket and no TCP listener. It installs Calendar without demo data and copies the empty database before writing. HTTP and scheduled jobs stay off. Each database accepts only its pinned fictional CSV in [experiment.py](experiment.py). One local organizer owns four 15-minute calendar.event records on January 8, 2027, using UTC throughout. The event name carries the two invented IDs. There are no attendees, alarms or queued emails.

After the Odoo transaction commits, separate PostgreSQL sessions [read the stored rows](readback.sql) and [project the audit columns](export.sql). Both exports must match the input bytes. The launcher stops the cluster on exit and prints the temporary results directory. To check a fresh run, substitute that directory ending in /run below.

```sh
bash audit-export.sh .. /absolute/path/to/run
```

## What this establishes

The Odoo Calendar model stored both scripted histories, including the deliberately conflicting entries. The single-start rule belongs to this exercise. The checked rows came from a second input file. No software repaired the first database. Only the events passed through Odoo. The desk tasks and promises remain fixtures. This exercise does not test a medical booking system, a live call, simultaneous writes, email delivery or patient outcomes.
