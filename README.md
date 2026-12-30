# Emble Labs · Evaluating enterprise AI agents

[Emble Labs builds custom AI agents and workflows](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose). These tests help a purchasing team check what a provider actually saved. Start with the [appointment test](#ai-agent-supplier-test) or [compare inbox approvals](#email-and-approval-tests).

**Evaluating an AI receptionist for an independent clinic?** [Check missed calls against the callback list and Odoo Calendar](skills/clinic-handover-audit/README.md). Four saved events hid a missing booking. [See the actual start times](skills/clinic-handover-audit/calendar-lab/baseline/records.csv) and [print the blank desk worksheet](skills/clinic-handover-audit/worksheet.html). [Test a cancelled booking in FHIR R4](buyer-review/clinic-handover/fhir/README.md). A delayed confirmation brought it back in one of two local simulations.

**Comparing supplier confirmations with Odoo purchase orders?** [Try a price change during buyer review](https://github.com/emblelabs/odoo-receipt-replay/tree/main/skills/odoo-supplier-confirmation). In this second fictional exercise the order changed after the buyer opened the email. A fresh check cut the proposed increase from $6 to $3.

**Using n8n?** [Import six clinic and purchasing examples](https://github.com/emblelabs/n8n-vs-langgraph-retries/releases/tag/workflow-audit-v1). In the [recorded run](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/d168574bc8e2c7e6a75b4ac0ccd7f9217d0a57ca/n8n/workflow-audit/results.json), four cases needed a human decision. See if your team spots the same four.

**Evaluating an MCP integration?** [Review the remote tools in VS Code](buyer-review/workflow-audit/README.md#connect-from-an-mcp-client) or [save the complete client test](buyer-review/sources/README.md#would-a-buyer-see-a-match-if-only-the-shipping-date-was-known). A supplier promises to ship today. Can the tool tell you whether the parts will arrive today?

**Can you reproduce both results?** [Run the two read-only MCP checks](https://github.com/emblelabs/.github/tree/main/buyer-review/workflow-audit) against our [saved booking counts](buyer-review/clinic-handover/fhir/evidence/summary.csv) and [purchase decisions](https://github.com/emblelabs/odoo-receipt-replay/blob/main/skills/odoo-supplier-confirmation/actions.csv). From the root of this repository, run `python3 -B buyer-review/workflow-audit/verify.py`. Add `--offline` to check the fictional records alone. [Book a 10-minute call](https://emblelabs.com/book?utm_source=github&utm_medium=referral) to discuss your own workflow.

**Will the next rep see the open task?** [Check an Odoo CRM handoff](buyer-review/sources/crm/README.md). In two of six fictional Odoo trials, the new rep owned the deal but archiving the previous rep removed its open task. [Download the four studies together](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/sources/crm/crm-handoff.zip).

**Use Codex or Claude Code?** [Install one supplier check](buyer-review/install/README.md) and try the fictional records. Two help desks each got one ticket wrong. Find out which mistake the switch introduced.

[Did the team check every change?](buyer-review/release-coverage/README.md) Compare the changes in five Emble Labs releases with the files we checked before launch. Verify the routing tool against the saved record.

[Download the data for seven studies](buyer-review/data/README.md). Five orders in our Odoo test showed twelve cartons received. Only one matched the delivery notes. [Recalculate the results offline](buyer-review/data/README.md#recalculate-the-findings-offline) or [inspect the counts](buyer-review/data/findings.json). No sign-in required.

**Who covers a missed run on Friday evening?** A $120 monthly support fee reversed the cheaper bid in our fictional example. [Compare two proposals at three volumes](buyer-review/rfp/quotes/README.md) and [check a handover](buyer-review/handover.md#what-if-the-person-who-set-up-the-schedule-leaves) without the original builder.

**Preparing a shortlist?** [Check the original records for a supplier shortlist](buyer-review/sources/README.md). Compare what two systems saved, [save the files at the cited revisions](buyer-review/sources/README.md#save-the-cited-files) and export the sources for your review.

**Testing recovery after an interruption?** [Replay three booking changes](buyer-review/booking-replay/README.md). In one example the mail service accepts three alerts, but one booking is missing and another appears twice. Inspect the 144 simulated calendar checks and run the test without an account.

**Is it safe to retry?** [Compare two crashes](buyer-review/booking-replay/recovery/README.md), one just before the simulated mail service accepts an alert and one just after. Ask each supplier how the operator could tell them apart.

**Choosing a team to build a custom AI agent?** [Read the RFP template](buyer-review/rfp/template/README.md) or [download both Word documents](https://github.com/emblelabs/.github/releases/tag/ai-agent-rfp-v1.0.0). Send the supplier brief on its own. Use the [worked review](buyer-review/rfp/template/review.md) to score the demo.

**Comparing suppliers?** [Run one field service demo with every team](buyer-review/rfp/README.md). Three of our four workflows returned all six counts correctly. Only one saved the correct visits and reminders every time.

### AI Agent Supplier Test

**Would the demo still work if you cancelled the other appointment?** A workflow that always cancelled the later visit passed all six checks in one demo and only two in the other. [Read the paired results](buyer-review/rfp/optional/paired.md).

[Download the appointment test (ZIP)](https://emblelabs.com/assets/resources/ai-agent-supplier-test-907bc02a9126.zip) · [Read the instructions for this version](https://github.com/emblelabs/.github/blob/c8fe153d2807fdbc4c21c39befd3717fe12e1f78/skills/ai-agent-supplier-test/SKILL.md) · [Run with Python](buyer-review/rfp/README.md#what-if-you-cancel-the-other-visit) · [Inspect the scoring code](skills/ai-agent-supplier-test/scripts/trial.py)

[Check a saved copy offline](buyer-review/current/README.md) before comparing two scores. The December 27 and 28 kits both have seven files. Only the newer scorer stops you from using the same response folder for both suppliers.

**Already have a copy?** Check which ZIP each team received before using a score. In a local rehearsal, we swapped two fictional briefs. Our earlier scorer gave the wrong reply 12 out of 12. [The corrected version](buyer-review/rfp/README.md#what-if-you-cancel-the-other-visit) stops if the saved ZIP has changed or a response folder appears twice. It cannot check which file you sent.

To try it with a coding assistant, ask it to “Prepare the same two fictional service visits for both suppliers. Give me the supplier ZIP and keep the answer key separate.” No calendar connection is needed.

### Email and approval tests

**Would you hire a team whose AI agent got eight of twelve requests right?** We got that result three ways. One rule opened three unwanted tickets. Another missed three valid requests. The third declined every draft.

[Open the worked example](profile/enterprise-agent-costs.ipynb) · [Try different limits in Colab](https://colab.research.google.com/github/emblelabs/.github/blob/main/profile/enterprise-agent-costs.ipynb) · [Print the vendor demo checklist](https://emblelabs.com/assets/resources/enterprise-ai-agent-vendor-checklist.pdf)

**If a manager approves an old proposal, what happens to work assigned since then?** [Run all 24 approval orders in LangGraph](https://github.com/emblelabs/langgraph-approval-tests). The same repository includes a printable supplier test and separate saved records from our project and booking applications.

## Check a clinic booking in Gemini CLI

[This extension](gemini-extension.json) includes two skills. [Clinic handover](skills/clinic-handover-audit/SKILL.md) compares promised times with saved appointments and desk tasks. [Supplier test](skills/ai-agent-supplier-test/SKILL.md) checks cancellations and reminders when one person has two visits.

Review the files before installing. Gemini CLI downloads the repository and enables its skills globally by default. At session start the CLI loads skill names and descriptions. [Activating a skill](https://geminicli.com/docs/cli/skills/) loads its instructions and grants access to its folder. These files add no startup commands, hooks, MCP servers or credential requests. Installation runs none of the included scripts. Use only fictional records and review any proposed command before running it.

```sh
gemini extensions install https://github.com/emblelabs/.github --ref main
gemini skills list
```

Start a new session and try “Use clinic-handover-audit with the bundled examples. Which booking is missing even though its time looks occupied?” To remove both skills, run `gemini extensions uninstall emble-booking-checks`.

## Two emails that look similar

Both messages mention a building pass and the North office. Only one asks for a pass.

* **F09.** The sender corrected South to North. The extra check blocked a valid request.
* **F11.** The sender asked to change a booklet’s delivery address. The old instructions quoted in the email were about a building pass. The agent drafted a pass request and both approval rules let it through.

[Check whether a release missed F04 or F09](https://github.com/emblelabs/ai-agent-email-evaluation/blob/main/regression/README.md) or [open F09 in the browser](https://emblelabs.com/tools/ai-agent-evaluation?utm_source=github&utm_medium=referral#F09). The draft named the right person. Only one rule let the ticket through.

Read the [original messages and expected outcomes on Kaggle](https://www.kaggle.com/datasets/emblelabs/ai-agent-evaluation-with-langgraph-and-28-emails) before looking at the saved tickets. [Run a private inbox trial](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/private-trial/README.md) with new fictional emails. Keep the answers private. Use the ticket history to record early writes in the worksheet, including tickets deleted before the final check.

[Check a supplier’s case study](https://github.com/emblelabs/.github/blob/main/buyer-review/README.md) before you score the demo. The worksheet covers the roles and results behind 19 links from two AI shortlists.

## Run the comparison

1. Open the notebook above. It includes the exact follow-up rows from the [source CSV](https://emblelabs.com/assets/research/langgraph-inbox/results.csv) and works with standard Python 3. The saved results are readable without running code.
2. Set the minimum number of useful tickets and the maximum number of unwanted tickets. Change the two error weights if you have evidence that one mistake costs more.
3. Run all cells. A low cost can still fail a required limit. Ask what happens to requests held for review and how long the sender waits.

We used Qwen3-0.6B with LangGraph and scripted approvals. The first 16 fictional emails informed the checks. This notebook evaluates only the 12 follow-ups. The sample measures the final queue in this experiment. It cannot tell you how often a real team would make these errors.

## Would a reviewer have enough information?

We captured the approval step for all 12 follow-ups. Six paused for review, but the action and employee ID produced only two distinct prompts. With just those two fields, even the best fixed rule in hindsight got only four of six right. The original messages were still in the workflow when it paused.

[Read the decision table](profile/approval-context.ipynb) · [Inspect the replay script](profile/replay_approval.py)

## Which request would n8n drop?

We delivered six drafts and repeated F03. Keeping the first message for each employee dropped two valid drafts, including F03. Keeping one copy of each message removed the repeat and preserved the six drafts. Three still needed a different decision.

[Run the n8n workflow](n8n/README.md) · [Compare three delivery orders](n8n/results.json)

[Compare n8n and LangGraph across four runs](https://github.com/emblelabs/n8n-vs-langgraph-retries). In both systems the first batch looked right. The difference between the two settings appeared when we replayed it.

## Can you trace a ticket back to the right email?

Two queues each held a single ticket titled “Review building pass for E-101.” Only one came from the pass request. The other came from an email asking for a parking map.

[Follow both messages through n8n, approval and Gitea](recovery/README.md) · [Inspect the final records in eight separate projects](recovery/results.json)

## Test the next system too

For F03, a correct draft was only the beginning. We passed it to a local Gitea project, simulated a lost confirmation and retried. Looking only for open tickets duplicated a closed one. A search including closed tickets fixed that case but still allowed two workers to race.

[Replay five tracker cases](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#gitea-retry) · [Compare providers on seven approval tasks](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)

We ran these tests ourselves. The results describe our experiments and carry no customer endorsement. [Discuss a workflow with Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief).
