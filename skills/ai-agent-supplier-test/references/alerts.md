# Is it safe to resend the organizer’s alert?

## Give both suppliers this exercise

Use mock bookings and disable outgoing mail. Label the suppliers X and Y. Show each only the quoted scenario.

> The organizer already has a 10:00 alert for booking B. The next batch contains A at 09:00, B moved to 11:00 and C at 12:00. All times are UTC. The worker stops during B’s alert. On restart, the worker can’t tell whether the mail service accepted it.
>
> Show the person on duty what happened to each booking. What would you do about B? What evidence would change your decision?

## Review notes

Have the tester stop the worker just before mock acceptance in one run and just after in another. Hide the mail log until the operator records both decisions.

**Hold B for review.** A blind retry can duplicate the alert. Silently closing it can lose the alert. Check that C proceeds while B waits.

Reveal the log. If the service accepted the alert, skip the retry. Acceptance cannot prove inbox delivery. An explicit refusal permits a retry only while the change is current. A missing entry alone settles nothing.

Before anyone retries, move B back to 10:00. Have the operator reopen the event, rule out resending 11:00 and explain whether a correction is needed.

| Record the evidence | X | Y |
| --- | --- | --- |
| First decision in each run and reason | | |
| When C was processed | | |
| B’s attempted time, current time and supporting record | | |
| Review owner, next check and final action | | |

Mark missing evidence **unknown**. Keep this result separate from the visit and reminder scores.

## Optional offline example

Run `python3 -B scripts/recovery.py` from the skill folder with Python 3.10 or later. The simulation scores neither supplier.
