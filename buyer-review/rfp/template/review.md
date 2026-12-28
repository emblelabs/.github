# Buyer review sheet

Use one copy per team. Keep your completed [Word review sheet](https://emblelabs.com/assets/resources/ai-agent-buyer-review.docx) internal. Reviewer [name] · Team [name] · Date [date] · Evidence [location].

[See the source records](../../sources/README.md) for examples of what to request in a demo. Use the supplier’s own records for their score.

For each row record two verdicts, one for visits and one for reminders. Both lists should show the same IDs and appointment times. Count duplicate records. Times below are UTC.

| Run and step | Expected on each list | Visits | Reminders |
| --- | --- | --- | --- |
| 1 · Move | V9879 09:00 and V2911 15:00 | [ ] | [ ] |
| 1 · Cancel | V2911 15:00 only | [ ] | [ ] |
| 1 · Retry | V2911 15:00 only | [ ] | [ ] |
| 2 · Move | V9879 08:00 and V2911 16:00 | [ ] | [ ] |
| 2 · Cancel | V9879 08:00 only | [ ] | [ ] |
| 2 · Retry | V9879 08:00 only | [ ] | [ ] |

**Match** requires a complete, correct list at the deadline. **Fail** means a saved record contradicts the expected outcome. **Unknown** means the evidence cannot settle the question. Record any premature success message separately.

### Supplier reference

Choose one result from the proposal. [Check the units against a second source](../../references/README.md) and keep the source links with the decision.

Customer [ ] · Implementing team [ ] · Task and dates [ ] · Baseline [ ] · Measured or projected [ ] · Customer confirmation [ ] · Outstanding question [ ]

### Operations after launch

For a scheduled workflow, keep the incoming operator’s run ID, the saved result and the old schedule’s retirement evidence together. Note who covers missed work, the promised hours and time zone, the response and recovery deadlines, and any additional monthly fee. Mark missing evidence unknown. [Compare the two support offers](../quotes/README.md).

### Decision

- Results [matches] + [failures] + [unknowns] = 12. First discrepancy [step, ID, source and time].
- Pilot cost [amount]. Monthly cost at expected volume [amount]. Staff review [hours]. Missing costs [items].
- Required approvals [evidence]. Pause and recovery procedure [evidence]. Unresolved risks [items].
- Decision [advance to pilot review, request evidence, retest or decline]. Reason [one finding]. Owner and deadline [name and date].

Hold the pilot if a required check fails, lacks evidence or crosses an approval boundary. Keep the first run alongside any retest. Even twelve matches leave cost, access, support and real operating conditions to review.

[Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#ai-agent-rfp) · [Replay data and method](https://github.com/emblelabs/.github/blob/ceb333dd75e6b04f7e8c127584336218fd335f79/buyer-review/rfp/optional/cutoff.md)

## Worked review · The reminder that disappeared

**Decision** · Hold the delayed cleanup workflow for a retest. Its final screens looked right in both runs, but each cancellation left a reminder pending past the agreed cutoff.

Emble Labs compared two of its own scheduling rules using the [RFP exercise](README.md). These SQLite simulations used fictional appointments. No outside supplier was evaluated, no AI model interpreted a request and no reminder was sent.

### What we observed

We required both lists to be correct at the end of each database update. We checked the active visits and pending reminders after each move, cancellation and retry across two runs.

| Evidence | Match by visit ID | Delayed cleanup |
| --- | --- | --- |
| Active visit lists | 6 of 6 matched | 6 of 6 matched |
| Pending reminder lists | 6 of 6 matched | 4 of 6 matched |
| All checks | 12 matches | 10 matches, 2 failures |
| Final lists alone | 4 of 4 matched | 4 of 4 matched |

The last row is a subset of the twelve checks. Neither workflow had missing evidence.

In run 1 the customer cancelled V9879. Only V2911 at 15:00 UTC should have remained. The visit list was correct. The reminder list still included V9879 at 09:00 UTC.

In run 2 the same problem affected V2911 at 16:00 UTC. The delayed rule cleared each obsolete reminder before processing the next request. Anyone who inspected only the final screens would have missed both failures.

### What the reviewer would ask next

Ask the workflow owner to repeat the cancellation and withhold the next request. At the agreed deadline, inspect the pending reminder list. If cleanup takes time, ask what prevents delivery during that interval. Keep the original failure and the retest together.

The rule that matched all twelve lists can proceed to further review. The exercise provides no evidence about implementation costs, permissions, support or performance under load. Leave those fields open.

[Inspect the 72 records](https://github.com/emblelabs/.github/blob/ceb333dd75e6b04f7e8c127584336218fd335f79/buyer-review/rfp/optional/cutoff.csv) · Filter the rule column to by-id and late-cleanup. Step B is cancellation. Step C is the retry.
