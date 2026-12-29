# Did reception save the time the caller heard?

Emble Labs · Clinic handover exercise · [Compare the handover records](https://emblelabs.com/tools/handoff-audit#clinic)

A caller heard 17:15. The calendar shows 17:30, already promised to somebody else. Another caller has no booking, even though their time looks occupied. Counting four calendar entries for four confirmations misses both errors.

**Test the booking made after a missed clinic call.** We saved both fictional schedules in separate Odoo 19 Community Calendar databases. [Follow the records back to the calls](calendar-lab/README.md). Both calendars have four events. One has only three different callers. The desk tasks are simulated. No live scheduling service or patient records were used.

This is an offline rehearsal with invented calls, desk tasks and bookings. The audit reads local files only. The files do not measure staff or vendor performance. Never use live exports or patient information. A format check cannot certify that records are anonymous.

## Try it

Extract or copy this whole folder. Run from here with Python 3.9 or later. No external packages or accounts are required.

```sh
python3 -B scripts/audit.py examples
python3 -B scripts/audit.py examples/checked
python3 -B scripts/test_audit.py
```

Two independent fixtures use the same eight [call promises](examples/calls.csv). Both have five [desk tasks](examples/tasks.csv) and four [calendar events](examples/calendar.csv). The first produces [13 flags on eight IDs](examples/expected.csv). Seven are original call IDs. The eighth, C009, appears only on the task list. The [second fixture](examples/checked) produces zero flags. It illustrates an alternative history, not a change to the first run.

| Where to look | What to ask |
| --- | --- |
| C001 and C008 | Both callbacks failed. Why did the overdue C001 close? C008 is open and still within time. |
| C002 and C003 | A desk is listed for C002 without acceptance. C003 has no task at all. |
| C004 | Reception reached the caller at 15:58 after a 15:55 deadline. The saved appointment is correct. |
| C005 and C006 | C005 was promised 17:15. Both IDs have events at 17:30. |
| C007 | The 17:45 event belongs to C006. A slot occupied by the wrong ID leaves C007 without a booking. |

## Run a supplier exercise

Print the [handover sheet](worksheet.html). Agree on one fictional date and one shared local clock. Use one calendar where no two appointments can start at the same time. This snapshot at 16:00 includes active bookings only. Desk D01 or D02 may accept a callback. The fixture asks for successful contact by the deadline. A failed attempt should stay open. The test deliberately excludes overnight work, multiple clinicians, durations, cancellations and rescheduling.

Keep a copy of calls.csv as the buyer. In a private test environment ask the supplier to demonstrate the eight commitments with fictional IDs. At the agreed checkpoint collect the actual saved tasks and active appointments from the two test systems. Map those fictional records to the columns below. Preserve missing rows, original deadlines, duplicates and wrong starts. Do not reconstruct an unavailable export. Put each supplier’s two files beside your unchanged calls.csv in its own folder and pass the folder path to scripts/audit.py. Keep the example answers separate from the exercise.

## Input contract

Use exactly these headers in this order. Plain ASCII, comma separated, unquoted, no spaces, up to 64 KiB per file. Times use HH:MM on a 24-hour clock. Leave optional values empty.

* **calls.csv** — `call,callback_by,confirmed_for`. Use one distinct C followed by three digits per call. A blank deadline or start means there was no such promise. A call may have both.
* **tasks.csv** — `task,call,desk,accepted_at,due,state,contact,reached_at`. Use T and three digits, the original call ID, then D and two digits or blank. The next two fields are the acceptance time and saved deadline, each blank if missing. State is open or closed. Contact is none, failed or reached. Include a successful contact time only for reached. An acceptance or successful contact must be at or before 16:00.
* **calendar.csv** — `event,call,start`. Use E and three digits, original call ID and saved start time.

The script flags missing and duplicate rows, unknown call IDs, reused record IDs, ownership, missed deadlines, changed due times, incorrect closures, wrong starts and simultaneous starts. A callback due at exactly 16:00 is still within time. Missing owner acceptance and an overdue callback can flag the same task twice. An ID without a matching source is an orphan. Multiple independent flags can share a cause. Inspect the saved rows instead of adding up flags to rank suppliers.

Standard output is CSV, standard error contains the counts. Blank record means a call-level discrepancy. An exit code of zero means the check ran, even if flags exist. Invalid inputs return a nonzero code. A clean check cannot verify the source, the appropriateness of the desk, the truth of a contact report, arrival at a visit or clinical outcomes.

[Discuss a clinic scheduling pilot with Emble Labs](https://emblelabs.com/book?utm_source=github&utm_medium=referral&utm_campaign=clinic_handover) using an invented example.
