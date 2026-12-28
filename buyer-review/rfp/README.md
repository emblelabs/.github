# How to test an AI agent before you hire a builder

**A live demo for teams choosing an enterprise AI agent builder** · Emble Labs · December 2026

A customer has two repairs booked for the same day. They move the projector visit, then cancel it. The original request arrives again. The dashboard shows one appointment and one reminder. Did the printer technician still get the job?

Check **which appointment survived**. A supplier can show the right totals while the technician heads out for the wrong job.

[Download the supplier packet](https://github.com/emblelabs/.github/releases/download/procurement-v1.0.0/supplier.zip) · [Download the evaluator kit with the expanded form](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/rfp/assessor/evaluator.zip) · [Read the brief](supplier/README.md)

**Already have the first kit?** [Replace the evaluator form (PDF)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/rfp/assessor/review.pdf). The [original download](https://github.com/emblelabs/.github/releases/download/procurement-v1.0.0/evaluator.zip) limited each evidence field to 22 characters. The new form fits 108, enough to keep the wrong time and the correction together. Save a fresh copy for each run.

**Preparing a written RFP?** Use the [editable supplier brief](template/README.md) and [worked buyer review](template/review.md). This two-run exercise uses a fresh pair of July appointments. Start each run from the records in the brief. The ZIP files above use a separate example.

**Choosing a service desk integration?** Ask each supplier to close one repair, then sign in as a crew member and find the second job on the same block. One rule lost the second repair from the queue even though the system kept every report. [See the five-report Odoo test](https://github.com/emblelabs/support-ticket-routing/blob/main/service-requests/README.md) and [compare both suppliers on one worksheet](https://raw.githubusercontent.com/emblelabs/support-ticket-routing/main/service-requests/dispatch.xlsx).

**Do the suppliers charge for retries?** Count billable runs per 100 requests and the staff minutes per request. [Put both proposals in the same worksheet](quotes/README.md) to see when their order changes.

## What if you cancel the other visit?

A workflow that always cancels the later visit passed all six checks in one demo. When we asked it to cancel the earlier visit it passed only two. [See the side-by-side results](optional/paired.md).

[Choose which records to inspect](optional/which-records.ipynb). Four pairs caught all three original problems. [See what those same pairs missed](optional/cutoff.md) when the cancelled job still had a reminder.

For a fresh comparison, use the [AI Agent Supplier Test skill](../../skills/ai-agent-supplier-test/SKILL.md) or run [the same script](../../skills/ai-agent-supplier-test/scripts/trial.py) from the repository root with Python 3.10 or newer. The two commands below are separate steps. Choose unused names for the trial folder and output file.

```sh
python3 -B skills/ai-agent-supplier-test/scripts/trial.py prepare trial
```

Give each team the same `trial/supplier.zip`. Keep the original folder intact and the evaluator key private. Save each team's two completed case folders under a separate directory, such as `return-A/case-1/` and `return-A/case-2/`. The downloads above are for the original single case.

```sh
python3 -B skills/ai-agent-supplier-test/scripts/trial.py score --require-match trial return-A return-B > checks.csv
```

Why keep the ZIP? We swapped two fictional briefs in a local test. Our earlier scorer gave the reply to the wrong brief 12 out of 12 and the correct reply zero. It compared the responses with the original key even though the packet had changed. The current script stops before scoring if the saved ZIP differs from the original or a response folder appears twice. [Run the checks](optional/test_paired.py) with `python3 -B -m unittest test_paired` from `optional/`. These were simulated replies, with no supplier involved.

Check the first difference in each team's saved records. A missing list leaves a question open. Ask to see the export before making a decision.

## Three runs had the right counts. Only one had the right records.

We ran the same three instructions through [four small SQLite workflows](optional/dispatch.py). Each step produced two lists, giving us six lists per run. We counted a list as correct only if every ID and time matched, with no extra or missing rows.

| Dispatch rule and saved records | Lists with the right count | Lists with the right records |
| --- | ---: | ---: |
| [Use the visit ID and ignore repeated requests](optional/records/by-id.csv) | 6/6 | 6/6 |
| [Cancel the customer’s latest visit](optional/records/last-for-customer.csv) | 6/6 | 2/6 |
| [Keep the original reminder after a move](optional/records/old-reminder.csv) | 6/6 | 5/6 |
| [Apply the move again on replay](optional/records/reopen.csv) | 4/6 | 4/6 |

The second run cancelled the printer visit. The third left a 9 am reminder for a 10 am job. By the end of the third run, the job and the outdated reminder had both disappeared. Looking only at the final screen would have missed that error.

[Reproduce the results offline](optional/usage.md#replay-the-four-dispatch-rules). We deliberately built three faults into separate variants. This tests an evaluation method with structured inputs. No AI model interpreted the messages and no real supplier was scored.

## Before you invite suppliers

Give every team the same [supplier PDF](supplier/brief.pdf), [starting records](supplier/start.csv), [three requests](supplier/requests.csv) and [blank export](supplier/snapshots.csv). For a blind exercise, choose your own IDs, dates and messages and keep the expected results separately. These examples and answers are public. The optional checker only supports the supplied version.

### Suggested wording for a request for proposals

> Please demonstrate one reschedule, one cancellation and one delayed repeat in the same test environment. Show each saved visit and reminder before and after each step. Identify the system that owns each record, what the AI decided, who approved it and any manual corrections. Tell us how long changes usually take to appear and agree with us on a cutoff before the demonstration. Leave the initial result visible if a correction is necessary. Explain how our team could pause the workflow and reconcile incomplete changes.

Use only the synthetic records. Disable outgoing messages. Agree on what matters for your process before the first supplier starts. If people routinely help with cancellations, record when they stepped in and ask what that costs at your expected volume.

## What the evaluator checks

Every entry is on 10 April 2030 UTC. Each active visit needs exactly one pending reminder advertising the same visit and time. Retained history and cancelled records stay outside both lists.

| Step | Active visits | Pending reminders | What can go wrong |
| --- | --- | --- | --- |
| A · Move V14 | V14 at 10:00, V15 at 14:00 | V14 at 10:00, V15 at 14:00 | The calendar changes but a reminder still says 9. |
| B · Cancel V14 | V15 at 14:00 | V15 at 14:00 | A match by customer alone removes the printer visit. |
| C · Replay the move | V15 at 14:00 | V15 at 14:00 | An old request restores the cancelled job. |

For each step, **match** requires evidence for both complete lists. **Fail** means an observed record contradicts the expected result. **Unknown** means the available evidence cannot settle it. Keep both the first run and any rerun. A later correction cannot turn the original failure into a clean run.

[Compare two exports with identical totals](optional/usage.md) or print the [evaluator form](assessor/review.pdf). An export that matches still needs independent inspection of the source, approvals and staff effort. This exercise tells you nothing about security, cost, general accuracy or performance at scale.

## Why we check two systems

In [our own calendar simulation](https://github.com/emblelabs/.github/blob/main/buyer-review/handover.md) a message could say 11 when the saved appointment was back at 10. A second system can tell a different story about the same event. The exercise above uses fictional field visits. We have no customer results for it.

[Check who built a supplier’s reference project](https://github.com/emblelabs/.github/blob/main/buyer-review/README.md) · [Compare enterprise AI agents on seven other tasks](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)
