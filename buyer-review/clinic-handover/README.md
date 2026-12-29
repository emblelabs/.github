# Who owns the callback?

Emble Labs · Administrative handover study · December 29, 2026

At 16:12, a receptionist accepts a callback due at 16:10. The caller still has not been reached. Can your system show both the new owner and the missed deadline?

We ran the same 15 fictional events through two local SQLite databases. One rule closes work on attempted contact and accepts a whole case at once. The other tracks the receiving desk, acceptance of each action and repeated messages. After every event we committed, closed the database and reopened it read-only to inspect the affected case.

| What the records showed | Shortcut | Checked rule |
|---|---|---|
| Callback C07 after a failed call and text | Closed | Open |
| Rows after the request arrived again | 2 | 1 |
| Referral R42 tasks after the letter arrived again | 4 | 2 |
| Acknowledgements recorded for the referring office | 3, including one too early | 1, after both actions were accepted |
| Callback checkpoints failed | 6 of 6 | 0 of 6 |
| Referral checkpoints failed | 6 of 7 | 0 of 7 |

**Read the handover.** In [the saved rows](evidence/readback.csv), read the checked policy at steps 4–8. Evening desk receives an offer. The old desk cannot accept it. Evening desk accepts the overdue callback at 16:12. A second failed attempt sets a new due time of 16:30. The original delay remains in the history.

**Read the letter.** In steps 9–15, the usual team is away. Staff have defined two administrative actions, verifying the packet and booking an administrative review. Referrals cover accepts only the first. The system withholds the acknowledgement and ignores a second copy of the letter. Once cover accepts both actions, the system records one acknowledgement addressed to the referring office. Both actions remain open and due at 16:40.

## What to ask a supplier

Try the same sequence in a test queue. Ask the receiving team to reopen the work list and show the old deadline, owner and outstanding actions. Ask the referring office how it can distinguish acceptance from completion. If existing phone and referral systems already preserve that history, use their controls. Consider a custom integration when a shift change or cross-system transfer loses it. [Compare handovers](https://emblelabs.com/tools/handoff-audit#clinic) or [discuss a pilot](https://emblelabs.com/book).

**Does the calendar keep a cancellation?** Our [separate FHIR R4 scheduling test](fhir/README.md) replayed a delayed confirmation after reception replaced the 17:15 booking. Both import rules left four distinct start times. One also left a fifth active appointment. [Compare the two results](fhir/evidence/summary.csv).

## Reproduce the records

Use Python 3.9 or later with the standard SQLite module. No packages, network, accounts or credentials are required. From this folder run

```sh
python3 -B replay.py
python3 -B -m unittest -v test_replay
python3 -B replay.py --output saved-run
```

The first command runs in a temporary directory. The last keeps both SQLite databases and exports in a new directory. Use a fresh path each time. The script compares all three exports byte for byte with the published copies.

* [Events](events.csv) use a single fictional day and local clock. The case ID identifies the original request or letter. Duplicate arrivals repeat the same contents. The team on an acceptance event is the desk attempting to accept.
* [Checks](checks.csv) describe the fixed expectations evaluated by [the code](replay.py). [Review](evidence/review.csv) scores each checkpoint once per policy. [History](evidence/history.csv) records one decision per step. [Readback](evidence/readback.csv) repeats case-level receipt counts for each task at a step. Never sum these counts. Blank accepted_by means nobody has accepted that task. Overdue means an open task is past its due time.
* Inside each SQLite file, tasks and receipts contain final state. History contains the ordered event decisions. The CSV snapshots retain intermediate task states.

## Scope

These are deliberately chosen failure cases. Later checks can fail because of one earlier mistake. Two cases cannot estimate a failure rate, savings or clinical benefit. The shortcut is a comparison rule we wrote. No named supplier was tested. The other rule was designed for this exact exercise. It assumes ordered events, one writer, trusted team labels and identical redeliveries. It does not handle revised letters, authentication, simultaneous updates or live delivery failures.

The actions were specified by staff roles in the fixture. No model read a letter or made a clinical decision. No patient data, calls, texts, messages, appointments, referrals or external records were processed. A locally recorded receipt cannot establish delivery. No live deployment, system integration or certification is claimed.

[Park Street Surgery](https://www.parkstreetsurgery.nhs.uk/practice-information/practice-information/meet-jackie-our-digital-receptionist/) describes reception transfer and staff review. [NHS Shared Business Services](https://www.sbs.nhs.uk/case-study/ada-automates-bedfordshire-and-luton-referrals/) describes referral acknowledgements at Cambridgeshire Community Services. [Arden & GEM](https://www.ardengemcsu.nhs.uk/showcase/case-studies/case-studies/deploying-rpa-to-streamline-the-referral-management-process-for-an-nhs-waiting-list-and-referral-service/) describes duplicate checks and follow-up. These examples motivated the questions. All timings, rules and data in this exercise are fictional.
