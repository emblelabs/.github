# Can a delayed message bring back a cancelled booking?

[Emble Labs clinic trial](https://emblelabs.com/tools/handoff-audit#saved-bookings) · [Five snapshots](evidence/summary.csv) · [Appointment records](evidence/appointments.json) · [Original Odoo experiment](https://github.com/emblelabs/.github/tree/beb5b7399825fe1545387949b7f4b8221840bd3d/skills/clinic-handover-audit/calendar-lab)

A receptionist replaces the 17:15 booking. The original confirmation arrives again. Both versions of our test end with **four caller IDs and four start times**. One also has a fifth active appointment. Counting distinct callers and times would miss it.

This is a local test of two import rules using fictional records and the Medplum SDK. We deliberately supplied the error. No clinic, patient or production scheduling system took part.

## What to ask a supplier to show

1. Confirm four appointments in a test calendar. Save the identifiers, the times promised on the calls and the records the receiving system actually stored.
2. Cancel the original 17:15 event E005. Replace it with R005 for the same caller C005 at the same time.
3. Deliver the original E005 confirmation again. Request the saved statuses for **both** event IDs. E005 should still be cancelled, and only R005 should be booked.
4. Check that each call has exactly one booked event at the promised start, with no other active event at that start. This exercise assumes a single room with capacity for one booking per start.

| Snapshot | Booked | Cancelled | Calls meeting all three checks |
| --- | ---: | ---: | ---: |
| First Odoo export | 4 | 0 | 1 of 4 |
| Separate checked Odoo export | 4 | 0 | 4 of 4 |
| After replacement | 4 | 1 | 4 of 4 |
| Old message overwrites E005 | 5 | 0 | 3 of 4 |
| Importer keeps E005 cancelled | 4 | 1 | 4 of 4 |

The two initial exports are independent fixtures. In the first, two callers share 17:30, C006 also occupies 17:45, and C007 has no event. Only C004 meets all three checks. We used the second export for two separate cancellation runs. In the guarded run, a replay can confirm a matching event or leave a cancelled event alone. A missing, ambiguous or conflicting record requires review. No replay authorizes a new booking or a change of time.

## Reproduce the evidence

From this folder, run the offline count and source comparison with standard Python 3.9 or later. It checks all 23 snapshot rows. The same events recur across snapshots.

```sh
python3 -B verify.py
```

For a fresh SDK run, install the locked dependencies with Node 24.19.0 and npm. The install needs package registry access or a populated cache. The replay itself runs locally. It compares its output byte for byte with both saved evidence files. An appointment missing its required status must fail validation.

```sh
npm ci --ignore-scripts --no-audit --no-fund
node replay.mjs
```

To check the saved records with a second implementation, use Python 3.12 in an isolated environment. This step parses each record with the FHIR 4.0.1 model in fhir.resources 6.1.0.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -B verify.py --r4
```

## What the software did

[replay.mjs](replay.mjs) accepts only the three pinned fixtures copied from the [original clinic kit](https://github.com/emblelabs/.github/tree/beb5b7399825fe1545387949b7f4b8221840bd3d/skills/clinic-handover-audit). It maps each event ID to an [R4 Appointment identifier](https://hl7.org/fhir/R4/appointment.html), carries the synthetic call ID in a logical Communication reference and uses one fictional Location participant. These references are identifiers only. Active Odoo rows are treated as booked, all times are UTC, and the date is January 8, 2027. Cancellation and replacement happen only in the simulation.

[Medplum MockClient](https://www.medplum.com/docs/bots/unit-testing-bots) 5.3.1 creates, reads, updates and searches the resources in memory. We indexed the R4 type, resource and search definitions and ran the SDK's structural checks. The saved JSON groups the Appointment resources by snapshot and omits only the mock storage IDs and metadata. The outer JSON object groups the results for comparison.

This tests one ordered retry. It cannot establish concurrent write safety, real network behavior, permissions, terminology or profile conformance, or compatibility with a specific electronic health record system. No SMART launch, medical use or external endorsement is implied.
