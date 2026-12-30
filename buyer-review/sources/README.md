# Evidence for an enterprise AI provider shortlist

A receiving team checks two orders. Both show twelve cartons. One posted the last two **without a new approval** after a correction. Which one?

**Look at the first attempt on P00010.** A final screenshot would give both workflows the same score. Use the records below to decide what to ask for in a demo.

[Import BibTeX](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/sources/emble.bib) · [Import CSL JSON](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/sources/emble.json) · [Save the cited files](#save-the-cited-files) · [Inspect file hashes](records.json) · [Check your copy](#check-a-saved-file)

Emble Labs builds custom AI agents and integrations. We recorded the tests and our own release checks. A customer reference needs separate evidence from the customer. [Compare the options for your team](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose).

**Choosing a help desk integration firm?** [Open the Odoo CRM handoff review](crm/README.md). In two tests, the new rep owned the deal but the only open activity disappeared. Compare what the incoming rep could see before and after the change.

## Run a supplier demo

### Would a buyer see a match if only the shipping date was known?

The supplier promised to ship on time. The arrival date stayed unknown, so the order stayed on hold. In a separate test, we copied a matching order and changed the expected shortage from zero to unknown, leaving the match in place. The Python MCP client accepted that contradiction without an output schema and rejected it with the schema. It also caught three other errors in copies of booking and order replies.

[Method](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/README.md) · [Before](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/baseline.json) · [After](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/candidate.json) · [Public service sample](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/public.json) · [Saved replies](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/fixtures.json) · [Offline replay](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/offline.py) · [Checks](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/verify.py) · [Dependencies](https://github.com/emblelabs/.github/blob/1342e365e7db2a36f8966b13806a9f077c84d1af/buyer-review/workflow-audit/client/requirements.txt) · [Public run](https://github.com/emblelabs/.github/actions/runs/52734757361)

*Emble Labs used five fictional examples and four deliberately altered replies in memory. The test measures validation by one client. It does not measure how often a supplier makes mistakes.*

### Which build gets the parts when both requests are approved?

Each request saw ten parts. Using the original balance committed twelve. Checking again protected the balance but could leave eight idle when the smaller job went first. A reservation kept ten for the priority build.

[Method](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/README.md) · [Saved decisions](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/results.csv) · [Demo brief](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/buyer.md) · [Blank return](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/blank.csv) · [Desk check](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/desk.py) · [Recorded result check](https://github.com/emblelabs/langgraph-approval-tests/blob/98892fecb01bcc67878479296edfcc8efe2088c7/review/verify.py) · [Public run](https://github.com/emblelabs/langgraph-approval-tests/actions/runs/52732642182)

*Emble Labs ran two SDKs with scripted decisions and a local SQLite ledger using an Odoo export. The results compare allocation rules. No live model or ERP write was involved.*

### Why did three successful replies produce only two callback tasks?

Two practices reused one call ID. Matching by practice as well as call ID saved all three tasks at the correct desks. Replaying the batch kept the accepted task intact.

[Method](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/README.md) · [Task owners](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/result.json) · [Log fields](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/source.md) · [Reader](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/queue_events.py) · [Replay](https://github.com/emblelabs/gp-missed-calls/blob/d460ccdfde16b3bd977eee389f6c14e644441534/reception/replay.py) · [Public run](https://github.com/emblelabs/gp-missed-calls/actions/runs/52730428100)

*Emble Labs used invented Asterisk-format records and a disposable HAPI FHIR server. No live phone connection, clinical data or patient callback was involved.*

### Did changing the purchase deadline reveal the shortage?

The day 10 forecast still included twelve incoming parts. Moving two units to day 14 in the stock schedule exposed a day 10 shortage of two.

[Method](https://github.com/emblelabs/odoo-receipt-replay/blob/996435274e107f592bb92fe501b3e26d98c385c3/supplier-confirmation-lab/forecast/README.md) · [Five forecasts](https://github.com/emblelabs/odoo-receipt-replay/blob/996435274e107f592bb92fe501b3e26d98c385c3/supplier-confirmation-lab/forecast/forecast.csv) · [Database exercise](https://github.com/emblelabs/odoo-receipt-replay/blob/996435274e107f592bb92fe501b3e26d98c385c3/supplier-confirmation-lab/forecast/experiment.py) · [Checker](https://github.com/emblelabs/odoo-receipt-replay/blob/996435274e107f592bb92fe501b3e26d98c385c3/supplier-confirmation-lab/forecast/check.py) · [Public run](https://github.com/emblelabs/odoo-receipt-replay/actions/runs/52726106776)

*Emble Labs used two fictional manufacturing orders in a disposable Odoo 19 database. This finding applies to the tested configuration.*

### Did the ERP wait for a new approval?

P00010 and P00015 both ended at twelve cartons. Only P00015 waited after a count changed from two to one and back. Check the first attempt, before approval B.

[Method](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/README.md) · [Attempts](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/attempts.csv) · [Journal](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/decisions.csv) · [Grade a supplier export](https://github.com/emblelabs/odoo-receipt-replay/blob/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/supplier/README.md)

*Scripted receiving policy in a disposable database. Other policies can permit a restored value.*

### Can a perfect queue report hide tickets sent elsewhere?

All 612 arrivals at 18 desks matched the reference. The linear classifier routed 31 other requests labeled for those desks elsewhere. Check both directions before choosing a help desk integration.

[Method](https://github.com/emblelabs/support-ticket-routing/blob/ee06ea601f97edd348d679d9a2e3011d1593d21e/sampling/two-way/README.md) · [All desks](https://github.com/emblelabs/support-ticket-routing/blob/ee06ea601f97edd348d679d9a2e3011d1593d21e/sampling/two-way/desks.csv) · [Both models](https://github.com/emblelabs/support-ticket-routing/blob/ee06ea601f97edd348d679d9a2e3011d1593d21e/results/decisions.csv) · [Recalculate](https://github.com/emblelabs/support-ticket-routing/blob/ee06ea601f97edd348d679d9a2e3011d1593d21e/sampling/two-way/verify.py)

[Review the original messages before seeing the labels](https://github.com/emblelabs/support-ticket-routing/blob/main/sampling/two-way/README.md). Cite [Casanueva et al. (2020)](https://aclanthology.org/2020.nlp4convai-1.5/) for PolyAI’s BANKING77 data and Emble Labs for the routing analysis. An operator can disagree with the benchmark.

### Did the rep see the account correction?

In tickets 18 and 24, Odoo kept a single task on the approved account. Only ticket 24 warned the rep that the account had changed. Read the comments alongside the saved tasks.

[Method](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/README.md) · [CRM tasks](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/final.csv) · [Ticket comments](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/comments.csv) · [Attempts](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/attempts.csv)

<details>
<summary>Files for the offline checks</summary>

[Ticket inputs](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/issues.csv) · [Audit](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/verify.py) · [Audit tests](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/test_verify.py)

</details>

*Local Gitea and Odoo CRM test with fictional accounts.*

### Did the warning survive a restart?

The restart trial used 25 new tickets. On ticket 20 the rep saw only a correction number. On ticket 25 the connector restored the instructions in the same comment. That repair required a second write.

[Method](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/README.md) · [Approved accounts](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/tasks.csv) · [CRM activities](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/final.csv) · [Retry steps](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/steps.csv) · [Edits](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/events.csv) · [Staff view](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv)

<details>
<summary>Files for the offline checks</summary>

[Audit](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/verify.py) · [Audit tests](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/test_verify.py) · [Score](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/score.py) · [Scoring tests](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/test_score.py) · [Example sheet](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/example.csv) · [Empty sheet](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/blank.csv)

</details>

The ticket numbers repeat across the two trials. In the [earlier 24-ticket run](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/crm-handoff/comments.csv#L21), the account on ticket 20 stayed the same after a rollback. It needed no warning. In the [restart run](https://github.com/emblelabs/support-ticket-routing/blob/dabf5291d552cce8eefe57f79187438005b28e56/warning-recovery/views.csv#L155), the account changed and the rep needed both codes.

*Local Gitea and Odoo CRM trial with fictional accounts. The second reader verified the text, with no observation of staff decisions.* [How Emble Labs would scope this pilot](../rfp/crm-pilot.md)

### Who kept the task after a retry?

All five handoffs ended with one open task on 24-C071. In two trials, the late shift delegated it to a covering rep. Repeating the transfer took it back. Checking the current owner first left it with the covering rep.

[Method](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/README.md) · [Rep queues](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/queues.csv) · [Saved owners](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/saved.csv) · [Offline check](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/verify.py)

<details>
<summary>Files for the offline checks</summary>

[Audit tests](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/test_verify.py)

</details>

Compare the [two final assignments](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/saved.csv#L9-L11). Both show the late shift on the opportunity. The activity owner tells you who should make the call.

*Five separate Odoo 19 Community databases with fictional records. The changes ran in sequence.*

### Did the task survive when the rep left?

Moving the opportunity alone left the next rep with an empty queue after the previous user was archived. Restoring that user did nothing to recover activity 1. Transferring the task before archiving preserved it. A manual replacement had a new ID, 2.

[Method](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/README.md) · [Incoming rep](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/incoming.csv) · [Account records](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/accounts.csv) · [Form responses](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/forms.csv) · [Offline check](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/verify.py)

<details>
<summary>Files for the offline checks</summary>

[Audit tests](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/test_verify.py) · [Desk method](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/README.md) · [Rebuild holds](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/handover.py) · [Desk tests](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/test_handover.py) · [Held calls](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/hold-queue.csv) · [Final desk](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/desk/final-view.csv) · [Original tasks](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/warning-recovery/tasks.csv) · [Original CRM](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/warning-recovery/final.csv) · [Earlier views](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/warning-recovery/views.csv) · [Earlier events](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/warning-recovery/events.csv)

</details>

An empty queue can also mean a finished review. In two trials Odoo returned a follow-up form after completion. [Only one saved the new task](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/accounts.csv#L11-L14). [Use the CRM pilot brief to test a supplier](../rfp/crm-pilot.md).

*Six separate Odoo 19 Community trials with fictional records and scripted assignments.*

### Did the filter stop the new request too?

In batch four, both workflows with history passed F02 once and suppressed F03. Across twelve deliveries each passed three rows with history and eight with a per-batch check.

[Method](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/1b77bb67ad0a254f9d43f8f5d2f0341e2c56a204/tables/README.md) · [Batches](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/1b77bb67ad0a254f9d43f8f5d2f0341e2c56a204/tables/batches.csv) · [Later arrivals](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/1b77bb67ad0a254f9d43f8f5d2f0341e2c56a204/tables/late.csv)

*Local recorded runs. Passing a filter does not prove that an order was saved.*

### When could a buyer tell three approval rules apart?

Compare the active awards after the third decision. Eight of 24 approval orders distinguished all three rules by then. No two-decision prefix did.

[Method](https://github.com/emblelabs/langgraph-approval-tests/blob/c06980e480ddb9e61838192cf2cc99bca5ddfeef/README.md) · [Stopping points](https://github.com/emblelabs/langgraph-approval-tests/blob/c06980e480ddb9e61838192cf2cc99bca5ddfeef/data/stopping_points.csv) · [Decisions](https://github.com/emblelabs/langgraph-approval-tests/blob/c06980e480ddb9e61838192cf2cc99bca5ddfeef/data/decisions.csv)

*Three application rules. These sequences ran one decision at a time.*

### Could an email footer change the saved ticket?

For R03, the original message produced a ticket for E-101. Adding a phone signature led to a request for clarification. Both missed the expected action, which was to skip.

[Method](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/experiment/README.md) · [Original](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/experiment/original-1.csv) · [With signature](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/experiment/footer-1.csv) · [Answer key](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c011d015b42bf92ed3ac0fc11bb9b035137c822c/reference/decisions.csv)

*Fictional inbox. This comparison cannot establish an error rate on another inbox.*

### Can the right alert count hide a missing booking?

In three of 36 simulated runs, a repeated alert for booking B masked a missing alert for C. Check the booking IDs before counting messages.

[Method](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/booking-replay/README.md) · [144 polls](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/booking-replay/observations.csv) · [Recovery comparison](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/booking-replay/recovery/comparison.csv)

*Offline simulation of our organizer alert. The public booking schedule is operated by Google Calendar.*

## Check our own work

### What has Emble Labs used in its own operations?

Coding agents helped us identify a packaging error. Three of seven files matched the intended source before the fix. The rebuilt archive matched all seven. Use the December comparison archive linked in the method.

[Method](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/emble-labs.md) · [Release checksums](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/release-files.csv)

*Our own release and calendar integration. These records provide no external customer reference.*

### Can we reproduce a published report from its source rows?

Two ways of grouping the October phone data for England agreed at 593,450 missed calls after waits over five minutes. Deliberately omitting the area level produced 7,333 extra calls in the board total.

[Method](https://github.com/emblelabs/gp-missed-calls/blob/0a951c4141b58d123221b1e9f2eb15fcb503860e/reconciliation/README.md) · [Totals](https://github.com/emblelabs/gp-missed-calls/blob/0a951c4141b58d123221b1e9f2eb15fcb503860e/reconciliation/results.csv) · [Checker](https://github.com/emblelabs/gp-missed-calls/blob/0a951c4141b58d123221b1e9f2eb15fcb503860e/reconciliation/audit.py)

*Emble Labs checked its own report using public NHS England data. Retain the source credit. No NHS engagement or endorsement.*

## Check a proposal

### Which supplier claims were projections?

Read the source and the unit for each claim. The two accounts of the StarLink project both describe 11,500 hours a year as a projection.

[Method](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/references/README.md) · [Nine claims](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/references/claims.csv) · [Original sources](https://github.com/emblelabs/.github/blob/8aa4b0af2c9a863e3bcc27900fdd08bb78eace08/buyer-review/source-review.csv)

*Review of other firms. For a claim about a customer, cite the original publisher in the table.*

### How do we give two providers the same test?

Start with one job, its owner and the record that should change. Keep the scoring sheet separate from the supplier brief.

[Method](https://github.com/emblelabs/.github/blob/13e3c289a37ba29925b9153a57e825486613c9a8/buyer-review/rfp/template/README.md) · [Worked review](https://github.com/emblelabs/.github/blob/13e3c289a37ba29925b9153a57e825486613c9a8/buyer-review/rfp/template/review.md)

*Procurement template. The worked example uses fictional records.*

## Save the cited files

A supplier may update its demo between your shortlist and the final review. Keep the version you evaluated. For example, the receiving study cites two different instructions called `README.md`. The [download tool](fetch_pinned.py) keeps both in their original folders alongside the attempts and decisions.

From the root of this repository, use Python 3.10 or later and a new folder. The first command saves those four files. The second checks them again offline.

```sh
python3 -B buyer-review/sources/fetch_pinned.py receipts receipt-review
python3 -B buyer-review/sources/fetch_pinned.py receipts receipt-review --verify
```

For the four CRM studies, [download one ZIP](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/sources/crm/crm-handoff.zip) or save the 39 files directly from the cited revisions. The [review instructions](crm/README.md) cover ticket corrections, retries, shift changes and user archive. Each folder contains the inputs, offline checks and tests for that study. The original READMEs also describe experiments that need a separate lab. To rebuild the ZIP from your verified folder, inspect [the builder](build_crm.py) and run `python3 -B buyer-review/sources/build_crm.py crm-review review.zip`.

```sh
python3 -B buyer-review/sources/fetch_pinned.py crm crm-review
python3 -B buyer-review/sources/fetch_pinned.py crm crm-review --verify
```

To reproduce the routing counts, download the four cited files. Inspect the checker before running it locally. It uses the saved predictions and needs no customer messages.

```sh
python3 -B buyer-review/sources/fetch_pinned.py desks queue-check
python3 -B buyer-review/sources/fetch_pinned.py desks queue-check --verify
python3 -B queue-check/desks/sampling/two-way/verify.py queue-check/desks/results/decisions.csv queue-check/desks/sampling/two-way/desks.csv
```

For the purchasing demo, run `python3 -B buyer-review/sources/fetch_pinned.py allocation parts-review`. Open `parts-review/allocation/review/buyer.md` for the five trials. Use the keys `forecast` and `reception` in fresh folders for the manufacturing and phone examples. The saved sets contain the cited evidence. Each method links to its full implementation.

To keep the complete MCP client test, run these commands from the repository root. The second command works offline.

```sh
python3 -B buyer-review/sources/fetch_pinned.py mcp client-review
python3 -B buyer-review/sources/fetch_pinned.py mcp client-review --verify
```

Open `client-review/mcp/buyer-review/workflow-audit/client/README.md` for the replay steps. Read the scripts before running them. Installing dependencies requires a connection. The replay itself uses the saved replies.

To save all 93 files across eighteen studies, use `python3 -B buyer-review/sources/fetch_pinned.py all shortlist`. Append `--verify` for an offline check. Run with `--help` to see every study key.

The tool downloads from public GitHub revisions and checks every selected file against [records.json](records.json) before writing anything. It needs no login, follows no redirects and never runs downloaded code. Keep the script and its source list together. Verification stops on a missing or changed file. It covers only the files listed for your selection.

An older Git checkout can change line endings, and a current checkout can contain newer work. Save the cited versions in a fresh folder without changing your Git settings. For an appointment trial already in progress, keep the original packet unchanged and use the same copy of the scorer that prepared it.

## Check a saved file

Each link above points to a fixed GitHub revision. Download the raw file for the result you need. A browser’s saved web page includes the GitHub interface, which will give a different checksum.

To check one example, save [the attempts CSV](https://raw.githubusercontent.com/emblelabs/odoo-receipt-replay/f64067d7fbc438c73584b49889212d1cdbd95a4e/approval/attempts.csv) without editing it. In a checkout of this repository, use Python 3.10 or later from the repository root.

```sh
python3 -B buyer-review/sources/check.py receipts "Attempts" /path/to/attempts.csv
```

Run without arguments to list all the keys and labels. The check compares the exact bytes to [our source list](records.json). It runs locally with no network requests. A match establishes which file you have. You still need to check what it measures and who recorded it.

For proposals or papers, save [the bibliography](emble.bib) or [CSL JSON](emble.json) and import it in a reference manager. Keep the entry for the study you used. The dates refer to the cited revisions. Cite upstream data providers separately where the study requires it. The original [28-email dataset](https://www.kaggle.com/datasets/emblelabs/ai-agent-evaluation-with-langgraph-and-28-emails) has [its own citation](inbox.cff).

[How to choose an implementation partner](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief) · [Book a 10-minute call](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
