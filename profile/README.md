## Enterprise AI agents and workflow automation

[Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral) builds custom AI agents for teams that need to connect inboxes, approval steps and existing business systems.

[See our own release checks and the records behind our tests](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/README.md). Each example identifies the system we used, the result and the limits of the evidence.

[Download the data for seven studies](https://github.com/emblelabs/.github/blob/main/buyer-review/data/README.md). Choose a single CSV or save all seven studies in separate folders and verify the files offline. No sign-in required.

[Try a failure in our booking workflow](https://github.com/emblelabs/.github/blob/main/buyer-review/booking-replay/README.md). Three alerts, two bookings. Run the offline test to find out which booking the organizer would miss. Then [decide whether to resend an alert after a crash](https://github.com/emblelabs/.github/blob/main/buyer-review/booking-replay/recovery/README.md).

[Emble Labs capabilities (one-page PDF)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/emble-labs-capabilities.pdf) · [Discuss a workflow with us](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief)

* **Choosing a platform?** [Compare n8n and LangGraph](https://github.com/emblelabs/n8n-vs-langgraph-retries) on the same twelve deliveries. Both caught repeats in this batch test. [Try the n8n workflow](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/7e7725a9203faf8ee827b62ad35f73a3b4e70aa6/n8n/corrections/README.md) to see what happens when the same request ID arrives with a different office. [Try a later retry](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/main/late-retry.ipynb) after two other requests. [Check the saved order](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/792392220e65686de235f32630edb1776fb6b516/idempotency/README.md) if a reply goes missing.
* **Checking a reference?** [See who built the workflow](https://github.com/emblelabs/.github/blob/main/buyer-review/README.md). We also [scored our own booking integration](https://github.com/emblelabs/.github/blob/main/buyer-review/emble-labs.md). [Check how our team caught an incomplete release](https://github.com/emblelabs/.github/blob/main/buyer-review/emble-labs.md#release-check).
* **Estimating savings?** [Compare the published accounts for StarLink, Radisson and BMW](https://github.com/emblelabs/.github/blob/main/buyer-review/references/README.md). Check which task the customer measured before applying a number to your own team.
* **Writing an RFP?** [Edit the enterprise AI agent brief](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/template/README.md) and [see what the final screen hides](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/template/review.md).
* **Running a demo?** [Give suppliers the same two visits](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/README.md). [Swap which visit gets cancelled](https://github.com/emblelabs/.github/blob/main/skills/ai-agent-supplier-test/SKILL.md) and ask both teams to show the reminders.
* **Testing an inbox agent?** [Write a private test for two suppliers](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/private-trial/README.md). Use fictional emails and keep the answer key offline. Check whether a ticket appeared before approval, even if someone deleted it later.
* **Connecting your help desk to a CRM?** [Check what a sales rep can see after a restart](https://github.com/emblelabs/support-ticket-routing/blob/main/warning-recovery/README.md). We saved 25 tasks in Odoo. Three Gitea tickets left the rep without a usable instruction. [Download the five-ticket exercise](https://github.com/emblelabs/support-ticket-routing/releases/download/desk-review-v1/desk-review.html).
* **Connecting an ERP?** [Check six Odoo receipt histories](https://github.com/emblelabs/odoo-receipt-replay). Five purchase orders showed all twelve cartons received. Only one closed on the right delivery. [Test five approvals from your own supplier](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/supplier/README.md).
* **Choosing a provider?** [Bring seven tests to a demo](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents). Record which tickets each team saves, misses or duplicates.

## What if two managers approve overlapping work?

One supplier wins the job of matching invoice lines. A second manager still has a proposal on screen for the whole project. Can that approval slip through? Can someone else still take the reporting task?

We ran [all 24 approval orders](https://github.com/emblelabs/langgraph-approval-tests) in LangGraph. A check on the entire board left work open in 18 orders after one pass. Checking the tasks covered by each decision let the unrelated work proceed. We also tried the same orders on our own project board and compared all 96 saved states.

[Print the two-page supplier test](https://github.com/emblelabs/langgraph-approval-tests/releases/download/v1.0.0/approval-check.pdf) · [Check the records from two concurrent approvals](https://github.com/emblelabs/langgraph-approval-tests/blob/main/observations/board-race.json)

## Three ways to score 8 out of 12 on an AI agent test

We tested whether an agent could read an email and decide when to open a building pass ticket.

One email asked for a booklet to go to a different address. It also quoted an old instruction to order a pass. The agent tried to order the pass.

We used 16 synthetic emails to refine the checks, then tried 12 new ones. Four needed a ticket. Eight didn't. Here's what landed in the test queue.

| Decision rule | Valid tickets saved | Unwanted tickets saved | Emails with the right queue outcome |
| --- | ---: | ---: | ---: |
| Approve every eligible draft | 3 of 4 | 3 | 8 of 12 |
| Add checks before approval | 1 of 4 | 1 | 8 of 12 |
| Decline every draft | 0 of 4 | 0 | 8 of 12 |

**Ask a provider to show what the agent missed as well as what it did wrong.** Declining everything earned the same score as either approval rule. The last column only checks the ticket record. It doesn’t tell you whether the agent asked a useful follow-up question.

[Try two providers on the same 28 emails](https://github.com/emblelabs/ai-agent-email-evaluation). Give each team the blank packet and compare its proposals against the saved records. You can run the comparison offline.

[Read the emails and inspect the LangGraph run](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#inbox-test) · [Get the data on Kaggle](https://www.kaggle.com/datasets/emblelabs/ai-agent-evaluation-with-langgraph-and-28-emails) · [Compare two providers on seven tasks](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)

### Would any of these rules pass your test?

Suppose you need at least two valid tickets and will tolerate one unwanted ticket. All three rules fail. Lower the minimum to one valid ticket and only the extra checks pass. If you score only the cost of the two errors, the extra checks can tie for first but never win outright on these 12 emails.

[Try your own limits in Colab](https://colab.research.google.com/github/emblelabs/.github/blob/main/profile/enterprise-agent-costs.ipynb) · [Read the analysis on GitHub](https://github.com/emblelabs/.github/blob/main/profile/enterprise-agent-costs.ipynb)

<details>
<summary>Reproduce the table with Python</summary>

Download [results.csv](https://emblelabs.com/assets/research/langgraph-inbox/results.csv) and run this in the same directory. The follow-up emails have IDs F01 through F12. A blank expected ID means the queue should stay empty for that email.

```python
import csv

with open("results.csv", encoding="utf-8") as f:
    cases = [r for r in csv.DictReader(f) if r["id"].startswith("F")]

for rule in ("if_approved", "with_checks", "if_declined"):
    saved = [r for r in cases if r[rule] == "1"]
    valid = sum(r["employee_id"] == r["expected_id"] for r in saved)
    correct = sum((r["employee_id"] if r[rule] == "1" else "") == r["expected_id"]
                  for r in cases)
    print(rule, valid, len(saved) - valid, correct)
```

</details>

### What could the reviewer see?

The new hire who needed a pass and the employee who only needed a parking map produced the same approval message. We checked the six requests that paused for review. The action and employee ID alone left only two distinct messages. The original email was still available for all six.

[Compare the two requests and replay the approval step](https://github.com/emblelabs/.github/blob/main/profile/approval-context.ipynb)

[Follow those two emails into the ticket queue](https://github.com/emblelabs/.github/blob/main/recovery/README.md). Two configurations left a single ticket with the same title. We had to check the request ID to find the one that came from the parking map email.

### What happened after approval?

We sent the approved draft from email F03 to a local Gitea issue tracker. A retry that checked only open tickets created a second ticket after someone closed the first. Searching closed tickets too caught it. Two workers could still duplicate the request when both read the empty queue before writing.

[Inspect all five Gitea tests and replay them locally](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#gitea-retry)

### What if the same employee sends two different requests?

[Run the n8n example](https://github.com/emblelabs/.github/blob/main/n8n/README.md). A rule that kept one message per employee dropped valid requests. We changed the delivery order three ways to see which ones survived.

### Evaluating a booking workflow?

We built the organizer alerts for our own Google Calendar. A live test booking showed up correctly. Then we tried a failure in a simulation. The meeting moved from 10 to 11 and back. The calendar said 10, but the last alert said 11.

[Check the six scenarios and a possible recovery rule](https://github.com/emblelabs/.github/blob/main/buyer-review/handover.md) · [See what happened in the live booking test](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#retry-results) · [Get the supplier checklist](https://emblelabs.com/assets/resources/enterprise-ai-agent-vendor-checklist.pdf)

### How many support requests need human review?

In a separate test on 3,080 public BANKING77 requests, a linear classifier sent 371 for review. Raising the target from 95% to 98% added 313 reviews. Of those, 243 assignments already matched the original label.

[Inspect all 77 queues and reproduce both routing methods](https://github.com/emblelabs/support-ticket-routing)

We tried two ways of picking 600 requests for review. Checking disagreements between the models left 122 automatic mismatches. Checking the narrowest gaps between the classifier’s top two choices left 49. One lost-card request still went to the top-up queue. [Inspect ticket 477 and the five categories that got worse](https://github.com/emblelabs/support-ticket-routing/blob/main/review-budget.ipynb).

[What happens when staff have no review slots left?](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/capacity/README.md) At the 98% setting, 684 requests were flagged for 600 slots. What should happen to the other 84? Try the calculation with your own totals.

### Research on GP phone access in England

How can a practice miss fewer calls and still have a higher missed-call rate? [Explore the data from 4,992 practices](https://github.com/emblelabs/gp-missed-calls) and reproduce the comparison using NHS England's public figures.
