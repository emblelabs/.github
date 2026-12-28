# How Emble Labs would pilot a help desk integration with Odoo CRM

**Ticket 25 says Beacon North. The approved price review in Odoo belongs to Beacon South. Which customer should Sales contact?**

Neither yet. Keep the task on the approved account and have Sales check the correction before anyone calls.

Emble Labs builds custom AI agents and workflow integrations. We’d propose this pilot for a team whose help desk and CRM disagree after a retry. A fixed rule can catch a changed customer code. An AI agent could help sort incoming requests, but Sales decides which account to use. If your current software already flags the conflict and preserves staff edits, start there.

## What a sales rep could see

In a [local Gitea and Odoo trial](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/README.md), we used 25 fictional tickets. On two of them, we stopped the connector after it posted a warning. We removed the instructions, leaving just a correction number, then restarted the connector and retried twice. We checked the result through a second account with read access.

| Ticket | After both retries | Decision |
| --- | --- | --- |
| [20](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv#L155) | The connector found the correction number and skipped the ticket. The rep had no instructions. | Stop. A comment count hid the missing warning. |
| [25](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv#L165-L166) | The connector restored the instruction to check activity 25 on 25-C071 before contacting 25-C017. | Review the [extra edit](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/events.csv#L41). Who allowed the connector to put deleted text back? |

[Check both accounts in Odoo](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/final.csv#L50-L51). A script ran this test. No customer was contacted. With just one automated write allowed, **16 of 25** tickets passed. Allowing one repair of the deliberately shortened text raised that to **17 of 25**. Someone could have removed the text on purpose, so we’d start with manual review.

## Before we switch off the connector

Have someone on your team rebuild the queue from the exports. In our [25-ticket handover](https://github.com/emblelabs/support-ticket-routing/blob/main/exit-review/desk/README.md), a comment-only export could lose ticket 2. The CRM still held its task.

Then have a second rep find a reassigned task under their own login. In a [separate Odoo 19 trial](https://github.com/emblelabs/support-ticket-routing/blob/main/exit-review/README.md), we moved the opportunity and archived the original user. The review disappeared. Transferring both first kept the original task. [Run the offline check with a supplier](https://raw.githubusercontent.com/emblelabs/support-ticket-routing/main/exit-review/crm-handover.zip) using a fictional renewal.

## What the pilot would cover

1. **Before we connect.** Supply a test queue, two fictional accounts and a saved CRM activity. Your administrator would grant read access to that activity and permission to post one warning in the test queue. Keep production records and outgoing messages disabled.
2. **Where we stop.** We’d compare the approved and current codes after a restart. Stop if a rep can’t identify the task and both accounts, if a retry duplicates the warning, or if any staff edit disappears. Hold incomplete warnings for a person to resolve. Sales keeps final approval.
3. **What you take away.** We’d provide the rule, [five repeatable checks](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/supplier-test.pdf), the saved results and instructions to switch the connector off. Your administrator would revoke its test access and return the queue to manual review.

This example covers our lab work. Ask for a comparable customer reference separately. Before starting a pilot, we’d agree on a delivery lead, dates, retention and support. Ask for separate setup and monthly quotes at normal and double volume.

[Compare our earlier CRM test on tickets 18 and 24](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#crm-handoff) · [Discuss a pilot with Emble Labs in 10 minutes](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
