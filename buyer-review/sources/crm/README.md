# Odoo CRM handoff audit for a help desk integration

**When a rep leaves, who gets the next call?** In six Odoo 19 tests the new rep owned the opportunity before the departing user was archived. In two, the open activity still belonged to the departing rep. Both open activities disappeared on archive. Transferring the activity first kept its original ID in the new rep’s queue.

[Download the four studies together (ZIP)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/sources/crm/crm-handoff.zip) · [Review the source list](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/records.json) · [Compare integration providers](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose)

Emble Labs builds custom AI agents and workflow integrations. We ran these four tests with fictional companies in Gitea and Odoo Community. The tests examine what a connector saved and what staff could see. They do not measure an AI model or a customer deployment.

## What to check before a rep leaves

Compare the opportunity owner, the activity owner and the activity ID together. Open [the incoming rep’s view](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/incoming.csv) and [the final database records](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/accounts.csv). For the opportunity on 24-C071, read the rows marked `schedule`, `archived` and `final` in order.

| Trial | Open activity before archive | What the new rep had at the end |
| --- | --- | --- |
| restore | 1, departing rep | None. Reactivating the user did not recover 1. |
| replace | 1, departing rep | New activity 2 after a manual replacement. |
| transfer | 1, incoming rep | Original activity 1. |
| done | None | Completion note and inactive original. |
| prompt | None | Odoo returned a scheduling action. No follow-up was saved. |
| next | New activity 2, incoming rep | Completion note and open follow-up 2. |

An [older Odoo forum answer](https://www.odoo.com/forum/help-1/what-is-the-process-to-offboard-a-user-in-odoo-is-there-a-checklist-of-steps-198521) suggests looking for unfinished activities after archive. That search alone would miss the two losses here. In [the code we tested](https://github.com/odoo/odoo/blob/8cbf39884b28b9f362c815fbfba4ff26229cde2f/addons/mail/models/res_users.py#L259-L262), archiving a user removes the matching activities. We used the ordinary active-record filter in a fresh database for each trial. Employee records, other versions and custom modules can work differently.

Ask the supplier to demonstrate the transfer in a sandbox, including a completed task. Keep access revocation on schedule. If a task is missing, check its history with a manager before recreating it.

## Three ways a correct total can hide a mistake

1. **A retry changes the owner.** [Five handoffs](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/saved.csv) all left one task. In the [rep queues](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/queues.csv), compare `overwrite` with `check`. Both moved the task to the covering rep. An old request took it back in the first case. Checking the current owner preserved the delegation in the second.
2. **A correction never reaches Sales.** In the [24-ticket study](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/README.md), tickets 18 and 24 each kept a price review on the approved account after the customer code changed. Only [the comment on 24](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/comments.csv) told the rep to check both accounts.
3. **Extra warnings mask absent ones.** In a [separate 25-ticket restart test](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/README.md), the rep could read 25 complete warnings across 29 comments. Five tickets had multiple comments. [Ticket 2 had none, and 5 and 20 had only a correction number](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/final-view.csv). Only 17 tickets ended with exactly one complete warning and no duplicate. One of those needed an edit. A one-write limit leaves 16.

Keep the study name with the ticket number. Ticket 20’s current account was 20-C071 in the [first export](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/issues.csv) and 20-C017 in the [restart export](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/tasks.csv). The restart record still lists 20-C071 as approved. Joining the tables on ticket number would mix two different situations.

**Considering a custom implementation?** Start with your existing system if its assignment rules cover the handoff. When a correction needs to cross systems and respect later staff edits, ask a provider to replay that change. [See how Emble Labs would scope the pilot](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/crm-pilot.md) or [book a 10-minute call](https://emblelabs.com/book?utm_source=github&utm_medium=referral).

## Check the saved records offline

Unzip the download. Open `SOURCES.csv` to see the revision, path and SHA-256 of all 39 study files. The exit folder includes its own copy of four ticket tables so its checks can run independently. You can read the tables without installing anything.

To run the audits, inspect the Python files first. Use Python 3.10 or later, with no extra packages. From the folder containing `START-HERE.md` use a POSIX shell. On Windows, enter each folder separately and run the Python commands there. Each study has its own verifier. Run the tests separately to avoid loading another study’s code.

~~~sh
(cd handoff/crm-handoff && python3 -I -B verify.py && python3 -E -s -B -m unittest -v)
(cd restart/warning-recovery && python3 -I -B verify.py && python3 -E -s -B -m unittest -v)
(cd shift/shift-review && python3 -I -B verify.py && python3 -E -s -B -m unittest -v)
(cd exit/exit-review && python3 -I -B verify.py && python3 -E -s -B -m unittest -v)
(cd exit/exit-review/desk && python3 -I -B handover.py && python3 -E -s -B -m unittest -v)
~~~

Expect 24 tickets and 44 attempts, 17 of 25 tickets with a single complete warning, five shift trials, six archive trials and 25 holds. The five test suites cover 26 checks in all. For the supplier sheet, run these examples from the same starting folder.

~~~sh
(cd restart/warning-recovery && python3 -I -B score.py example.csv)
(cd restart/warning-recovery && python3 -I -B score.py example.csv --allow-restore)
(cd restart/warning-recovery && python3 -I -B score.py blank.csv)
~~~

The example has four passes and one review. Allowing one verified repair gives five passes. An empty sheet leaves all five unknown.

For a separate integrity check use [the source downloader](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/README.md#save-the-cited-files) with `crm` and `--verify`. The archive covers the saved records only. Follow the original repository instructions for optional interactive demos or fresh database runs. No CRM login, live tickets or customer records are needed here.
