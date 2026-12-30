## Enterprise AI agents and workflow automation

[Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral) builds custom AI agents that connect help desks, inboxes and business systems.

**When should you bring in Emble Labs?** Consider us when a change in one system can leave another team working from the wrong record. If your current software can already keep both records in sync and preserve staff edits, start there.

**Two tests you can run before choosing a supplier**

* [Clinic missed calls and booking](https://github.com/emblelabs/.github/tree/main/skills/clinic-handover-audit). Which caller lost a slot even though four bookings appeared in Odoo Calendar? [See what a late confirmation did to a cancelled appointment](https://github.com/emblelabs/.github/tree/main/buyer-review/clinic-handover/fhir) in a local FHIR test.
* [Supplier email to Odoo Purchase](https://github.com/emblelabs/odoo-receipt-replay/tree/main/skills/odoo-supplier-confirmation). Can an approval overwrite a price the buyer just negotiated?

[Run six fictional cases in n8n](https://github.com/emblelabs/n8n-vs-langgraph-retries/releases/tag/workflow-audit-v1) or [check the underlying records with Python](https://github.com/emblelabs/.github/tree/main/buyer-review/workflow-audit). Compare the [five appointment snapshots](https://github.com/emblelabs/.github/blob/main/buyer-review/clinic-handover/fhir/evidence/summary.csv) and the [buyer’s approval history](https://github.com/emblelabs/odoo-receipt-replay/blob/main/skills/odoo-supplier-confirmation/actions.csv). We saved the records in local Odoo and FHIR tests. The checks never connect to your systems.

**Can the integration catch a bad answer?** [Run the five-case MCP client check offline](https://github.com/emblelabs/.github/blob/main/buyer-review/workflow-audit/client/README.md). A supplier promises to ship ten parts. We check what keeps the order on hold when nobody knows how many will arrive on time.

For example, a support rep corrects the customer on a ticket after Sales has already opened a task. [Our proposed CRM pilot](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/crm-pilot.md) shows what the next rep should see and who decides which customer to contact.

We tested three workflows using fictional data. [Check seven related studies against their source files](https://github.com/emblelabs/.github/blob/main/buyer-review/data/README.md#recalculate-the-findings-offline).

* **Support and CRM.** We [connected Gitea to Odoo](https://github.com/emblelabs/support-ticket-routing/blob/main/warning-recovery/README.md). When the rep left, moving the opportunity alone cost us the open task in a separate lab. [Compare six Odoo handovers](https://github.com/emblelabs/support-ticket-routing/blob/main/exit-review/README.md) or [audit all four CRM studies offline](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/crm/README.md).
* **ERP receiving.** [Two Odoo orders](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/README.md) both showed 12 cartons. P00015 waited for fresh approval after an edit. P00010 used the old approval.
* **Inbox approvals.** [Extra checks in LangGraph](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#inbox-test) cut unwanted tickets from three to one. Two required tickets went missing. [Catch both regressions in a release check](https://github.com/emblelabs/ai-agent-email-evaluation/blob/main/regression/README.md).

In our own release process, [coding agents caught three missing files](https://github.com/emblelabs/.github/blob/main/buyer-review/emble-labs.md#release-check). The next two versions both had seven files, yet only one caught a reused response folder. [Check your copy before comparing scores](https://github.com/emblelabs/.github/blob/main/buyer-review/current/README.md). Ask separately for customer references.

[Book a 10-minute call](https://emblelabs.com/book?utm_source=github&utm_medium=referral) to scope a pilot. Bring one tricky request and the record you expect to see.

## Workflows to test before a pilot

| Workflow | What we saw in a sandbox | What to check |
| --- | --- | --- |
| Production planning | Two approvals committed twelve parts when only ten were due. A reservation protected the main build. | [Try the five approval cases](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/buyer.md) or [inspect the Odoo forecast](https://github.com/emblelabs/odoo-receipt-replay/blob/996435274e107f592bb92fe501b3e26d98c385c3/supplier-confirmation-lab/forecast/forecast.csv) |
| Phone queues | Two practices shared a call ID. Three successful replies hid a missing callback task. | [Check the receiving desks in HAPI FHIR](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/README.md) |
| Clinic callbacks | The second desk accepted an overdue call two minutes late. | [Find who owns the next attempt](https://github.com/emblelabs/.github/blob/main/buyer-review/clinic-handover/README.md) |
| Referral tracking | One letter arrived twice. The checked queue kept two actions and recorded one acknowledgement. | [Check the receiving team’s saved rows](https://github.com/emblelabs/.github/blob/main/buyer-review/clinic-handover/evidence/readback.csv) |
| Supplier email to ERP | Two orders ended with the same dates. One accepted an old approval twice. | [Inspect the purchase order changes](https://github.com/emblelabs/odoo-receipt-replay/blob/0cb66b527379bfb691898f120a0f70ed6a5dda7f/confirmation/README.md) |

These exercises use fictional records. [Compare the workflows](https://emblelabs.com/tools/handoff-audit?utm_source=github&utm_medium=referral#clinic) with the controls your current system already provides.

For a real planning question, [compare missed calls across English general practices](https://emblelabs.com/tools/gp-phone-access?utm_source=github&utm_medium=referral#shared-cover). In October 2026, 2,556 of 4,838 eligible practices had a local missed-call peak outside both network peaks. Check the local hours before pooling phone cover.

## Compare suppliers

[Compare help desks or appointment workflows in Codex or Claude Code](https://github.com/emblelabs/.github/blob/main/buyer-review/install/README.md). Each tool works on fictional records. The Python checks also run without an assistant.

* **Check who can read the ticket.** We assigned seven disputed requests to one reviewer. [See what both branches could still read](https://github.com/emblelabs/.github/blob/main/buyer-review/branch-routing.md).
* **Test a reporting agent.** Two calculations for Essex both give 55.72%. Only one covers weekends. [Check whether the agent can tell which report to use](https://github.com/emblelabs/.github/blob/main/buyer-review/README.md#which-report-covers-the-weekend).
* **Compare two bids.** An evening support charge changes which quote costs less in our example. [Use the offline worksheet](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/quotes/README.md) to compare coverage, retries and staff time at three volumes.
* **Check the source behind the answer.** Our test office moved the pass desk. [All three answers cited the right page and gave the old location](https://github.com/emblelabs/ai-agent-email-evaluation/blob/9d7e818d39cf7cd5209203e769cf4bdf41b8a033/knowledge/README.md). [Try the handover](https://github.com/emblelabs/ai-agent-email-evaluation/blob/7d523eaaa29dd6c0859a23b3c13cb91a44295279/knowledge/HANDOVER.md) with someone who didn’t build the workflow.
* **Plan the demo.** [Run seven checks on one request](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents) or [edit the RFP template](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/template/README.md). [See what a final screenshot can hide](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/template/review.md).
* **Give both teams the same job.** [Cancel one of two repair appointments](https://github.com/emblelabs/.github/blob/main/buyer-review/rfp/README.md), then [switch which one gets cancelled](https://github.com/emblelabs/.github/blob/main/skills/ai-agent-supplier-test/SKILL.md). Compare the reminders still scheduled.
* **Check a claim.** [Identify who built the workflow](https://github.com/emblelabs/.github/blob/main/buyer-review/README.md). Compare [published accounts for StarLink, Radisson and BMW](https://github.com/emblelabs/.github/blob/main/buyer-review/references/README.md) before using a savings estimate.

[Emble Labs capabilities (PDF)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/emble-labs-capabilities.pdf) · [Plan a custom integration](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief) · [Supplier checklist](https://emblelabs.com/assets/resources/enterprise-ai-agent-vendor-checklist.pdf)

## Inspect a saved decision

### Which account should the rep contact?

[Read the warnings on tickets 20 and 25](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/warning-recovery/README.md#one-comment-two-very-different-outcomes). Both tickets had a correction number. Only ticket 25 told the rep which account to check before calling. [Try five support tickets offline](https://github.com/emblelabs/support-ticket-routing/releases/download/desk-review-v1/desk-review.html).

### Which delivery completed the order?

We followed [six fictional orders](https://github.com/emblelabs/odoo-receipt-replay) through to [draft vendor bills in Odoo](https://github.com/emblelabs/odoo-receipt-replay/blob/2cde4ea58ca7dde315c40616b0810493341e621f/invoice/README.md). Five totals matched. Four hid a repeated receipt or a different item. See which reviewer could send the discrepancy to purchasing.

[Run the receipt check offline](https://github.com/emblelabs/.github/blob/main/buyer-review/data/verify-a-study.ipynb) with the twelve original transfer lines. [Check a supplier’s approval records](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/supplier/README.md) against the edits that came first.

### What if two managers approve overlapping work?

One manager awards part of a project while another still sees a bid for the whole job. In [24 approval orders](https://github.com/emblelabs/langgraph-approval-tests), checking the entire project left work open 18 times after one pass. Checking only the tasks covered by each decision let unrelated work proceed.

[Save the editable two-page form](https://raw.githubusercontent.com/emblelabs/langgraph-approval-tests/main/approval-check.pdf) and record each decision during the demo. [Compare all 96 steps](https://github.com/emblelabs/langgraph-approval-tests/blob/2a895cab975b96d6eced0ad103217fda5abb1de2/returns/README.md#use-your-saved-pdf) to catch a missed award even if the final assignments look right. [Inspect two concurrent approvals](https://github.com/emblelabs/langgraph-approval-tests/blob/main/observations/board-race.json).

### Three ways to score 8 out of 12 on an AI agent test

We used 16 fictional emails to refine our building pass checks, then tried 12 new ones. Four needed a ticket. Even declining every draft scored 8 out of 12.

| Rule | Valid tickets | Unwanted tickets |
| --- | ---: | ---: |
| Approve eligible drafts | 3 of 4 | 3 |
| Add checks | 1 of 4 | 1 |
| Decline all | 0 of 4 | 0 |

[Try the 28 emails](https://github.com/emblelabs/ai-agent-email-evaluation) or [write a private test](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/private-trial/README.md). Decide how many missed requests you can tolerate. [Try different limits in Colab](https://colab.research.google.com/github/emblelabs/.github/blob/main/profile/enterprise-agent-costs.ipynb) or [read the notebook](https://github.com/emblelabs/.github/blob/main/profile/enterprise-agent-costs.ipynb).

<details>
<summary>Reproduce the table with Python</summary>

Download [results.csv](https://emblelabs.com/assets/research/langgraph-inbox/results.csv) and run this in the same folder. A blank expected ID means no ticket should be saved.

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

[Review two identical approval messages](https://github.com/emblelabs/.github/blob/main/profile/approval-context.ipynb). One employee needed a pass, the other a parking map. [Check the request IDs](https://github.com/emblelabs/.github/blob/main/recovery/README.md) to tell the tickets apart.

## What happens on a retry?

* **Approval changed.** The same email came back with instructions to place an order. The receipt belonged to a review request. [Check the decision behind a receipt](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/main/idempotency/README.md#same-message-different-approval).
* **Ticket closed.** In a local test, a worker checking only open issues created a duplicate. [Replay five Gitea tests](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#gitea-retry).
* **Office changed.** [Compare n8n and LangGraph](https://github.com/emblelabs/n8n-vs-langgraph-retries) across 12 deliveries. [Change the office](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/7e7725a9203faf8ee827b62ad35f73a3b4e70aa6/n8n/corrections/README.md), [retry after two other requests](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/main/late-retry.ipynb) or [check the order after a lost reply](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/792392220e65686de235f32630edb1776fb6b516/idempotency/README.md). [Using the employee ID alone](https://github.com/emblelabs/.github/blob/main/n8n/README.md) dropped valid requests.
* **Meeting moved twice.** Google Calendar handles our bookings. We [built the organizer alert](https://github.com/emblelabs/.github/blob/main/buyer-review/emble-labs.md) and [checked one live booking](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#retry-results). In [a simulation](https://github.com/emblelabs/.github/blob/main/buyer-review/handover.md), the meeting moved back to 10 while the alert still said 11. [Replay a missed alert](https://github.com/emblelabs/.github/blob/main/buyer-review/booking-replay/README.md) or [decide whether to resend after a crash](https://github.com/emblelabs/.github/blob/main/buyer-review/booking-replay/recovery/README.md).

## Research data

* **Which tickets never arrived?** All 26 requests sent to the virtual card desk matched its label. Five more with that label went elsewhere. [Review original BANKING77 messages with the model answers hidden](https://github.com/emblelabs/support-ticket-routing/blob/main/sampling/two-way/README.md).
* [Support routing across 77 queues](https://github.com/emblelabs/support-ticket-routing). Among 3,080 BANKING77 requests, reviewing the 600 closest calls left 49 automatic mismatches. Reviewing 600 model disagreements left 122. [Inspect ticket 477](https://github.com/emblelabs/support-ticket-routing/blob/main/review-budget.ipynb) or [test what happens when review slots run out](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/capacity/README.md).
* [Clinic queue transfers in English and Malay](https://github.com/emblelabs/support-ticket-routing/blob/main/queue-transfer/README.md). The phone and waiting room screen both showed the right room at the end. An old message briefly sent the visitor back to registration.

* [GP phone access in England](https://github.com/emblelabs/gp-missed-calls). Why can a practice miss fewer calls and still have a higher missed-call rate? Reproduce the comparison across 4,992 practices. [Compare two UK phone plans](https://github.com/emblelabs/gp-missed-calls/blob/main/phone-queue/monthly/README.md) over the same 900 billed minutes with different monthly volumes.

[Source records and methods](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/README.md) · [Check the results of seven studies](https://github.com/emblelabs/.github/blob/main/buyer-review/data/README.md) · [Inbox data on Kaggle](https://www.kaggle.com/datasets/emblelabs/ai-agent-evaluation-with-langgraph-and-28-emails)
