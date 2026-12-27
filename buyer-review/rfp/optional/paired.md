# Which visit would your supplier cancel?

A customer has two service visits. Suppose you ask a team to move the later visit, cancel it, then process a delayed copy of the move. A shortcut that always cancels the last appointment can look perfect. Reset the system. Try moving and cancelling the earlier visit instead.

## What changed when we swapped the target?

We ran [four small dispatch workflows](dispatch.py) against both cases. Each step produced two saved lists, active visits and pending reminders. We compared every ID and appointment time in each list. A single extra, missing or mistimed record fails that list.

| Rule | Matching lists when targeting the later visit | Matching lists when targeting the earlier visit | Lists with the right count across both cases |
| --- | ---: | ---: | ---: |
| Use the visit ID and ignore repeated requests | 6/6 | 6/6 | 12/12 |
| Cancel the customer’s latest visit | 6/6 | 2/6 | 12/12 |
| Leave the original reminder after the move | 5/6 | 5/6 | 12/12 |
| Apply a repeated move again | 4/6 | 4/6 | 8/12 |

The shortcut got **every count right**. When asked to cancel the earlier job it removed the later one. In case 1 we expected V2911 at 15:00 UTC to survive. Instead the system still showed V9879 at 09:00 UTC. We saw the same error in both lists after cancellation and after the repeat.

The workflow with the outdated reminder failed only at the first step. By the end, cancellation had removed the evidence of that mistake.

[Try your own combination of checks](which-records.ipynb) · [What changed when we added two more faults?](cutoff.md)

[Check all 48 comparisons](paired.csv) · [Create a fresh pair for a supplier demo](../../../skills/ai-agent-supplier-test/SKILL.md)

## Reproduce the comparison

From this folder in a full copy of the repository, use Python 3.10 or newer. Choose a new output filename.

```sh
python3 -B paired.py --seed 44 --pairs 10 > replay.csv
diff paired.csv replay.csv
```

The [program](paired.py) runs each rule in a new in-memory SQLite database for each case. It derives the expected visits from the starting rows and the approved move. Only the other visit should remain after cancellation and replay. Reminders must advertise the same times as active visits. It then checks that the supplier scoring tool gives the same verdicts with the four exports in both orders.

The CSV includes one pair, seed 44. Rows show the case, the target’s place in the schedule, dispatch rule, request step, list type and expected and observed records. A vertical bar separates records. The count column is 1 when the list has the expected length. MATCH requires identical records regardless of row order. The other nine seeds check the software. They vary examples of the same two actions and one repeat.

We deliberately introduced one fault in each of three variants. The workflows used structured instructions and assumed approval of the first two requests. No supplier, language model, real appointment or outgoing reminder was involved. A successful run cannot establish production reliability, operating cost or who approved a change.

Emble Labs · December 27, 2026

[Run the same checks on your own exports](../README.md#what-if-you-cancel-the-other-visit) · [Compare two providers on a ticket workflow](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)
