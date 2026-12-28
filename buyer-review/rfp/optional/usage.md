# Check the visits and their reminders

Run these commands in this folder with Python 3.10 or newer. The checker works offline and only reads the named CSV. The examples are fictional.

```sh
python3 -B check.py clean.csv
python3 -B check.py wrong-id.csv
python3 -B check.py missing.csv
python3 -B test_check.py
```

The first example matches all six lists. In the second, the count looks right after the replay. One visit remains and one reminder is pending. The reminder names **V14**, the canceled visit. In the third, the last reminder export is missing. You need that export to judge the result.

## Prepare a comparison

Use a test system with no real messages. Start with V14 at 09:00 and V15 at 14:00 UTC on April 10, 2030 for one fictional customer. Capture **all** active visits and **all** pending reminders in the test system after each step.

| Step | Action | Expected IDs and appointment times in each list |
| --- | --- | --- |
| A | Approve moving V14 to 10:00 | V14 at 10:00 and V15 at 14:00 |
| B | Approve canceling V14 | V15 at 14:00 |
| C | Replay A with the same request ID and payload, without another approval | V15 at 14:00 |

Keep the original exports for review. Use a copy of the following header and enter one row per record, retaining duplicates. Include only the four columns shown. IDs use letters, digits, underscores or hyphens. Use UTC, including the date and final Z. For reminders, enter the appointment time **shown to the customer**. The time the notification would go out is irrelevant.

```csv
step,type,visit_id,appointment_utc
A,visit,V14,2030-04-10T10:00Z
A,reminder,V14,2030-04-10T10:00Z
```

For a confirmed empty list, use one row such as `B,reminder,EMPTY,`. Leave the entire list out if its export is unavailable. An incomplete export that looks complete cannot be detected reliably.

Run `python3 -B check.py demo.csv` with your file. MATCH means the list agrees with the expected records. FAIL identifies a discrepancy. UNKNOWN flags missing or malformed evidence. A broken header or unassignable row makes the entire file unknown. Exit codes are 0 for all matches, 1 for discrepancies and 2 for any unknown, even if another list failed.

Check the approval history, replay identity and delivery logs separately. Matching snapshots cannot prove who approved a change, whether the replay ran, or whether anyone received a message.

## Replay the four dispatch rules

Keep the supplier and optional folders side by side. In the optional folder, run the following with Python 3.10 or later. Use a fresh filename if you have already saved your own work as rerun.csv.

```sh
python3 -B test_dispatch.py
python3 -B dispatch.py last-for-customer > rerun.csv
python3 -B check.py rerun.csv
```

Expect a nonzero exit code from the checker in that example. After B and C the visit and reminder both name the projector job. The printer job is missing. Compare the [last visit for this customer](records/last-for-customer.csv) with the [requested ID](records/by-id.csv). Then check what happens when an [old reminder survives](records/old-reminder.csv) or the [canceled visit reopens](records/reopen.csv). Each CSV captures one run.

Every run reads the same starting visits and requests, creates a fresh in-memory SQLite database and uses one transaction per request. The baseline stores processed request IDs, updates the visit and reminder together, and cancels by visit ID. Each alternative changes one behavior. The replay variant skips the duplicate check, so saving the old move re-creates the cancelled visit. The other two change how cancellation picks a visit or how a move updates the reminder.

The program uses structured fields directly. It assumes an operator approved the first two distinct requests. It does not interpret customer text, authenticate an operator, test concurrent requests, deliver reminders or evaluate anyone’s live service.
