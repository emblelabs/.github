# How Emble Labs would pilot a help desk integration with Odoo CRM

**Ticket 25 says Beacon North. The approved price review in Odoo belongs to Beacon South. Which customer should Sales contact?**

Neither yet. Keep the task on the approved account and have Sales check the correction before anyone calls.

Emble Labs builds custom AI agents and workflow integrations. We’d propose this pilot for a team whose help desk and CRM disagree after a retry. A fixed rule can catch a changed customer code. An AI agent could help sort incoming requests, but Sales decides which account to use. If your current software already flags the conflict and preserves staff edits, start there.

[Use the same brief with each supplier](https://emblelabs.com/custom-ai-solutions?utm_source=github&utm_medium=referral#crm-pilot). Download a copy before the demo and fill in the task ID as you watch.

[Check the four CRM studies offline](../sources/crm/README.md). The ZIP includes the records and the tests. Keep ticket numbers separate between runs.

## What a sales rep could see

In a [local Gitea and Odoo trial](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/README.md), we used 25 fictional tickets. We shortened five warnings to just the correction number. Here are two of those tickets after a restart and two retries. We checked the result through a second account with read access.

| Ticket | After both retries | Decision |
| --- | --- | --- |
| [20](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv#L155) | The connector found the correction number and skipped the ticket. The rep had no instructions. | Stop. A comment count hid the missing warning. |
| [25](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv#L165-L166) | The connector restored the instruction to check activity 25 on 25-C071 before contacting 25-C017. | Review the [extra edit](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/events.csv#L41). Who allowed the connector to put deleted text back? |

[Check both accounts in Odoo](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/final.csv#L50-L51). A script ran this test. No customer was contacted. With just one automated write allowed, **16 of 25** tickets passed. Allowing one repair of the deliberately shortened text raised that to **17 of 25**. Someone could have removed the text on purpose, so we’d start with manual review.

## Can the next rep find the task?

Ask the supplier to show the covering rep’s queue. A dashboard can show one open task throughout a handoff even when the wrong person owns it.

1. **Repeat a transfer.** Move a test task to the late shift. Let that rep delegate the call, then replay the transfer. Record the task ID, account and owner before and after. In our [five Odoo handoffs](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/README.md#who-kept-the-task-after-a-retry), every run ended with one task. Only the retry that checked the current owner respected the delegation.
2. **Try a departure.** In a separate test, transfer the opportunity and its task before archiving the original test user. Ask the incoming rep to find the same ID. [Moving the opportunity alone](https://github.com/emblelabs/.github/blob/main/buyer-review/sources/README.md#did-the-task-survive-when-the-rep-left) lost the task. Restoring the user did not bring it back. A replacement had a new ID.
3. **Disconnect the integration.** Have a teammate reconstruct the queue from the exports. In our [25-ticket handover](https://github.com/emblelabs/support-ticket-routing/blob/main/exit-review/desk/README.md), a comment-only export could lose ticket 2. The CRM still held its task.

[Run the offline handover check](https://raw.githubusercontent.com/emblelabs/support-ticket-routing/main/exit-review/crm-handover.zip). The two ownership studies used separate Odoo 19 Community test databases and fictional renewals. We ran the changes in sequence. They do not establish what happens with simultaneous edits.

## What the pilot would cover

1. **Before we connect.** Supply a test queue, two fictional accounts and a saved CRM activity. Your administrator would grant read access to that activity and permission to post one warning in the test queue. Keep production records and outgoing messages disabled.
2. **Where we stop.** We’d compare the approved and current codes after a restart. Stop if a rep can’t identify the task and both accounts, if a retry duplicates the warning, or if any staff edit disappears. Hold incomplete warnings for a person to resolve. Sales keeps final approval.
3. **What you take away.** We’d provide the rule, [five repeatable checks](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/supplier-test.pdf), the saved results and instructions to switch the connector off. Your administrator would revoke its test access and return the queue to manual review.

## Who takes over if the integration stops?

Before a trial, agree on a delivery lead, dates and a name beside each decision. This is the split we’d propose for the test queue.

| Decision | Who acts | What to check |
| --- | --- | --- |
| Pause the connector | Your administrator revokes the test permission. | A new test ticket stays in the manual queue. No automated comment appears. |
| Reconcile unfinished work | Emble Labs supplies the saved task IDs and warnings. Your Sales lead checks them against Odoo. | Every disputed account has a reviewer who can find the task. Leave unresolved tickets on hold. |
| Restart the trial | Your lead authorizes a restart and your administrator restores test access. We’d replay a previously handled ticket with the administrator present. | No duplicate warning appears and the staff edit survives. If either check fails, return to manual review. |

A pilot ends with a handover. Your team decides whether to deploy. Before agreeing to production support, have a replacement operator demonstrate a scheduled handoff in the test queue. [Check the schedule and each connection](../handover.md#what-if-the-person-who-set-up-the-schedule-leaves), then verify the warning and CRM task without help from the original builder.

Agree separately on service hours, response and recovery targets, retention and support fees. [Compare what each quote covers](quotes/README.md) at normal and double volume. The pilot proposal includes no ongoing coverage commitment.

These are proposed steps based on fictional tickets. Ask for a comparable customer reference separately.

[Compare our earlier CRM test on tickets 18 and 24](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#crm-handoff) · [Discuss a pilot with Emble Labs in 10 minutes](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
