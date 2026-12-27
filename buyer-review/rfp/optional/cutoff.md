# What should we save during an enterprise AI agent demo?

Ask the supplier to pause **after cancellation and before the next request**. Save the pending reminders while the job is still cancelled. The next request might clean up a mistake you needed to see.

[Choose two checks in Colab](https://colab.research.google.com/github/emblelabs/.github/blob/main/buyer-review/rfp/optional/which-records.ipynb) · [Read the original exercise](which-records.ipynb) · [Inspect all 72 comparisons](cutoff.csv)

## A clean final screen can arrive too late

One customer has two visits. In the first run, move V9879 to 09:00, cancel it, then send the original move request again. Leave V2911 at 15:00 alone. In the second run, start over and make the changes to the later visit instead.

For this exercise the supplier agrees to finish each change before reporting success. We deliberately delayed the reminder cleanup in one workflow. The fictional appointments below fall on July 29, 2030. All times are UTC.

| When we looked | Active visits | Pending reminders |
| --- | --- | --- |
| After moving V9879 | V9879 at 09:00 and V2911 at 15:00 | Both match the visits |
| After cancelling V9879 | V2911 at 15:00 | **V9879 at 09:00** and V2911 at 15:00 |
| After the repeated request | V2911 at 15:00 | V2911 at 15:00 |

In this variant a cleanup runs just before the next delivery. It removes the obsolete reminder even though the repeated request itself is ignored. No message went out. The record shows a pending reminder at the agreed cutoff. It cannot tell us whether a downstream service would have sent it.

If the real service updates reminders in the background, agree on the deadline before the demo. Take one snapshot at that deadline and another after recovery. Ask the supplier what prevents an outdated reminder from leaving in between.

## Can two checks catch the errors?

We tested two visits, three requests and two lists per request. That gives 12 lists to inspect per workflow and 66 ways to choose two. In the [first exercise](paired.md), four pairs exposed all three planted errors. Each checked a reminder list after a move and a list after replaying the move in the earlier-visit case.

We kept those four pairs and changed the workflows. **All four missed both new failures.**

| New behavior | What exposed it |
| --- | --- |
| Cancel the first visit for a customer | On the later-visit task, the system kept V2911 at 16:00 instead of V9879 at 08:00. Both lists had the right count. |
| Delay reminder cleanup | Both tasks left a reminder for the cancelled visit at the cancellation cutoff. The final screen was correct. |

Across all five planted faults, no pair worked. Eight of 220 three-list selections did. We selected the checks with full knowledge of the errors. A different workflow could fail elsewhere. Keep all twelve lists, compare identifiers and times, and record missing evidence as unknown.

## Reproduce the exercise

Use Python 3.10 or later in this folder of the full repository. The commands run locally with the standard library. Choose a fresh filename for the export.

```sh
python3 -B cutoff.py > my-results.csv
diff cutoff.csv my-results.csv
python3 -B -m unittest test_cutoff test_paired test_dispatch
```

[Six SQLite workflows](dispatch.py) run from the same two starting visits. The [comparison](paired.py) checks the [supplier scoring tool](../../../skills/ai-agent-supplier-test/SKILL.md) in both orders. An [independent test](test_cutoff.py) reconstructs the IDs and times. Seed 44 reproduces the table. One reference rule and five intentionally faulty rules used structured instructions, with no model, suppliers or live customers involved. These counts measure what the chosen records reveal in this example. They cannot estimate how often a vendor makes mistakes.

Emble Labs · December 27, 2026 · [Get the supplier brief](../README.md) · [Compare enterprise AI workflows](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)
