# How do you test an AI workflow supplier after a booking alert fails?

**Ask the operator to decide whether to resend a reschedule alert, then check the next booking.** In two Emble Labs tests, the worker stopped with exactly the same saved records. In one, the mock mail service had already accepted the alert. In the other, it hadn’t. A supplier who automatically retries risks a duplicate. One who closes the task risks losing the alert.

[Download the two-minute exercise](https://github.com/emblelabs/.github/releases/download/alert-recovery-v1/alert-recovery.html) · [Compare two suppliers on paper](../../../skills/ai-agent-supplier-test/references/alerts.md) · [Get the offline test kit](https://github.com/emblelabs/.github/releases/tag/alert-recovery-v1)

Open the downloaded HTML in a browser. Decide what to do before revealing the mail history. The exercise uses fictional records. It works offline and sends nothing.

## What happened to the next booking?

B was originally booked for 10:00. The next check showed three changes. A was new, B moved to 11:00 and C was new. In the [original test](https://github.com/emblelabs/.github/blob/805555c83c16d6fd35a8aaa55763159118089366/buyer-review/booking-replay/README.md), a failure at B could stop the worker before C. In the second design we saved all three changes first and tracked each alert separately.

| In 36 matched runs | Original script with simulated services | Offline queue |
| --- | ---: | ---: |
| C accepted on the first check | 24 | 36 |
| C accepted five minutes later | 6 | 0 |
| C never accepted | 6 | 0 |
| B’s 11:00 alert accepted twice | 12 | 0 |

**The tradeoff was 12 unresolved reviews.** In each one, the simulated service accepted B but recording success failed. The new worker held B for a person to check. An explicit refusal led to a retry on the next check while B was current. The original script had no review queue.

[Inspect all 36 comparisons](comparison.csv) against [the 144 original checks](../observations.csv). We used six processing orders, three conditions at B (normal, explicit refusal, failed save), and two later states of C (present or absent). These deliberately chosen cases tell us how the rules differ. They cannot predict production error rates.

## Can the operator tell which alert went out?

We separately stopped a Python worker process on each side of a simulated mail acceptance. Both times, A was complete, B was uncertain and C was pending. On restart, both workers held B and processed C on the next check. Only the evaluator could read [the two hidden histories](crashes.csv).

1. **Check the exact attempt.** Identify the booking, revision and attempt number. Reusing the first refusal after a second attempt reached the service caused a duplicate during development. The [regression test](test_recovery.py) now rejects both the old decision and its evidence reference.
2. **Reopen the booking.** If B moved back to 10:00, the earlier 11:00 alert is stale. Ask who decides whether a correction is needed. An absent booking needs verification too.
3. **Keep uncertainty visible.** A missing receipt alone cannot justify a retry. Even a service acknowledgement cannot establish inbox delivery. In particular, [Google MailApp](https://developers.google.com/apps-script/reference/mail/mail-app) returns no delivery receipt from sendEmail.

## Reproduce it

From the repository or extracted kit root, use Python 3.10 or later with SQLite. The third command checks the original replay separately with Node.js 20 or later.

```sh
python3 -B skills/ai-agent-supplier-test/scripts/recovery.py
python3 -B buyer-review/booking-replay/recovery/test_recovery.py
node --test buyer-review/booking-replay/booking.test.mjs
```

The [worker](../../../skills/ai-agent-supplier-test/scripts/recovery.py) uses separate temporary SQLite databases for the queue and simulated mail service. Each poll reopens storage. A failed local update rolls back. The two crash checks terminate only their own disposable child processes. Add `--csv comparison` or `--csv crashes` to the first command to inspect the output.

This is a single-worker experiment. A reviewer must independently verify any receipt. The code checks the decision and reference, and cannot authenticate an external record. Superseded and absent alerts need a separate manual review. There is no live calendar, client deployment, throughput test or automated correction here.

Emble Labs builds custom AI agents and workflows. Use [our booking workflow and original results](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#retry-results) to compare the supplier’s evidence with ours, or [book a 10-minute review](https://emblelabs.com/book?utm_source=github&utm_medium=referral).
