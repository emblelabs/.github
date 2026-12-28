# Can three booking alerts cover only two bookings?

In one Emble Labs simulation, the mail service accepted **three alerts for three changes**. One reschedule appeared twice. A third booking disappeared from the calendar before the script tried to send its alert. The total looked right. Checking which bookings the messages covered exposed the mistake.

## Run the check

From this folder, use Node.js 20 or later. No install, account or network access is needed.

```sh
node --test booking.test.mjs
```

Expect six passing tests. The [replay](replay.mjs) must match [all 144 recorded polls](observations.csv), including the failures. A pass means the result is reproducible.

## Follow one failure

At minute 0 the script alerts on booking B at 10:00 and saves that time. At minute 5 it sees A at 09:00, B moved to 11:00 and C at 12:00, in that order. C is absent from both later polls. Times are UTC. The table excludes the initial B alert.

| What happens at B | Accepted at minute 5 | Accepted at minute 10 | Total | Distinct bookings alerted |
| --- | --- | --- | ---: | ---: |
| No fault | A, B, C | None | 3 | 3 |
| Mail rejects B | A | B | 2 | 2 |
| Mail accepts B, then saving B fails | A, B | B | 3 | 2 |

Both failures stop the poll before C. A’s saved time survives. B’s saved time stays at 10:00, so the next poll retries the move. C has disappeared from the input by then. Its absence alone cannot tell us why. The unchanged poll at minute 15 makes no attempts.

## Does the order matter?

We tried all six orders, each with three conditions and with C either present or absent on retry. Across 36 runs, the script attempted C immediately in 24, five minutes later in 6 and never in 6. In **3 runs** (ABC, BAC, BCA), a duplicate B alert hid the missing C alert in the total. All three involved a failed save and C disappearing before retry.

For a supplier demo, ask for each booking’s attempted alert, mail acceptance and saved start time after a failed poll and its retry. Check what happens to a booking that disappears between those polls.

[In the recovery experiment](recovery/README.md), saving all three changes before sending let the simulated service accept C on the first check in all 36 cases. Twelve alerts for B still required review. [Compare the same ABC failure with both designs](recovery/comparison.csv?plain=1#L7).

## What the evidence covers

We recorded the CSV locally by running the unmodified Emble Labs organizer alert script with a simulated clock, calendar, mail service, lock and storage. Each run starts empty. Only saved properties persist between polls. The public replay models the alert loop for eligible synthetic bookings. The private script is excluded.

In the CSV, `B10` and `B11` are the same booking at different hours. `new-` and `move-` identify the alert type. `write` interrupts the save after acceptance. Empty lists appear as blank fields. The order and fault columns describe the minute 5 poll only.

Mock acceptance does not establish inbox delivery. These deliberately chosen cases do not measure live failure rates, calendar ordering, guest confirmations or cancellation handling.

[See what Emble Labs built for its own calendar](../emble-labs.md) · [See the three-booking test on the enterprise page](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#booking-replay)
