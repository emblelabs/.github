# Download the data behind seven Emble Labs studies

**Which delivery closed the order?** Five test orders in Odoo showed all twelve cartons received. Only P00004 had ten from GRN-318 and two from GRN-319. During a demo, ask the supplier to open the two transfers and match the numbers to the delivery notes.

[Run the receipt check in Jupyter](verify-a-study.ipynb) · [Check the results from all seven studies](#check-the-results) · [Download individual files](#download-individual-files) · [Recalculate the findings offline](#recalculate-the-findings-offline)

## Check the results

Emble Labs builds custom AI agents and integrations. These are our own experiments and analyses. Use them to choose a test for a potential supplier. For examples of other providers’ customer work, [check who implemented each project](../references/README.md).

| Kaggle study | How we tested it | Result and scope |
| --- | --- | --- |
| [LangGraph approvals](https://www.kaggle.com/datasets/emblelabs/langgraph-approval-tests-for-enterprise-ai-agents) | [Try the four proposals in different orders](https://github.com/emblelabs/langgraph-approval-tests/blob/ef9946522b3ef4acf584efafce792b738929631e/README.md) | After two sequential approvals, saved assignments distinguished all three rules in 0 of 24 orders. Status messages distinguished them in 12. [Check one example](#ask-for-the-response-too). |
| [Inbox decisions](https://www.kaggle.com/datasets/emblelabs/ai-agent-evaluation-with-langgraph-and-28-emails) | [Compare an email with the saved ticket](https://github.com/emblelabs/ai-agent-email-evaluation/blob/38027274d8375c2d1b1ca9b1484009d225779369/README.md) | On 12 fictional follow-up emails, basic approval, extra checks and automatic rejection each left eight correct queues. Requiring a correct proposal too gave scores of 3, 1 and 0. |
| [BANKING77 routing](https://www.kaggle.com/datasets/emblelabs/banking77-ticket-routing-with-human-review) | [Set a limit on manual reviews](https://github.com/emblelabs/support-ticket-routing/blob/189dd6cccda39511284368abe8d9d867950cae3d/README.md) | None of eight settings kept both reviews at or below 400 and automatic label mismatches at or below 50 on 3,080 benchmark requests. No staff decisions were measured. |
| [Odoo receipts](https://www.kaggle.com/datasets/emblelabs/odoo-goods-receipt-tests-for-ai-agents) | [Trace each transfer to its delivery note](https://github.com/emblelabs/odoo-receipt-replay/blob/2cde4ea58ca7dde315c40616b0810493341e621f/README.md) | Five of six fictional orders posted twelve cartons. Only P00004 matched both delivery notes and quantities. We tested our own connectors in Odoo. |
| [n8n and LangGraph retries](https://www.kaggle.com/datasets/emblelabs/n8n-vs-langgraph-for-ai-workflow-retries) | [Replay four batches of emails](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/9d8ef664b9fc784a196f8dad099c20b88a515bcb/README.md) | With 12 sequential deliveries, each filter passed eight messages using only the batch, and three with history. The test stopped before orders were written. |
| [GP calls in October](https://www.kaggle.com/datasets/emblelabs/gp-phone-access-in-england-october-2026) | [Rank the Monday surge by volume and percentage](https://github.com/emblelabs/gp-missed-calls/blob/3a8e3186cfc0f0de05e85f23020ba27ed255e123/monday/README.md) | In 8 of 36 areas, Monday calls from 8 to 10 am exceeded the next two hours by at least 50%. Requiring 80% practice coverage left 4 of 30 areas. The missing volumes are unknown. |
| [GP calls across two months](https://www.kaggle.com/datasets/emblelabs/gp-missed-calls-in-england-sep-to-oct-2026) | [Compare area rates with individual practices](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/README.md) | From September to October, the pooled missed-call rate fell in all 36 areas. It rose at 2,018 of the 4,992 matched practices. Repeat calls count. |

For the inbox comparison, a blanket rejection can leave the queue empty on the right emails even when the agent misunderstood them. [Inspect the proposals and the saved tickets](https://emblelabs.com/tools/ai-agent-evaluation?utm_source=github&utm_medium=referral). For the English GP studies, each area is an integrated care board area.

## Ask for the response too

Suppose A offers to match invoice lines. W offers to do that **and** report any differences. Only one person can own each task. Approve A, then W. Ask the supplier to show both the assignment list and the reply to W.

| Rule in our test | Saved assignments | Reply to W |
| --- | --- | --- |
| Reject only identical proposals | A and W | `assigned` |
| Ask for another review after a change | A | `review again` |
| Reject overlapping work | A | `conflict` |

The last two lists look identical. One sends the manager back to review. The other flags the overlap. Ask who will handle the unassigned reporting work in each case.

To verify, open [the approval records](https://emblelabs.com/assets/research/langgraph-approvals/decisions.csv). Filter `approval_order` to `AWCB` and `step` to 2. Compare `awards` and `outcome` for `exact`, `version` and `overlap`. The separate board exercise is excluded.

Across all 24 orders, look at the history through step three. The saved awards distinguish the three rules in eight orders and the replies in 18. These counts tell you which demonstrations reveal a difference. They cannot tell you how often a conflict will happen at work.

## Check one study

[Open the notebook](verify-a-study.ipynb) to see the two transfers for P00004. To check them offline, use **Download raw file** and run all cells in Jupyter with Python 3.10 or later. The twelve transfer lines are included. No Odoo account or API key is needed.

To check another study, set `study` and `folder` in the notebook and run all cells again. Read the last result. The opening example always shows the same six orders. Use the [original CSV files](#download-individual-files) with their exact names. Several studies use `decisions.csv`, so the notebook checks the bytes before calculating.

**Already have the approval CSV?** Save [fetch.py](fetch.py), [manifest.json](manifest.json) and [reproduce.py](reproduce.py) together. From that directory, run this command with the path to the folder that contains `decisions.csv`.

```sh
python3 -I -B reproduce.py --study approvals --flat ./approvals
```

This checks only the CSVs used in the selected calculation. To verify every file in a study, including supporting material, [save the study with Python](#save-a-study-with-python).

## Recalculate the findings offline

[View the seven results and source filenames as JSON](findings.json). To check the arithmetic, save [fetch.py](fetch.py), [manifest.json](manifest.json) and [reproduce.py](reproduce.py) together in a clean directory. Use Python 3.10 or later. No additional packages are needed.

```sh
python3 -I -B fetch.py all ./studies
python3 -I -B reproduce.py ./studies
```

The first command downloads 17 files into a new directory. Run it once. The second works offline. It checks all 17 files against the manifest, reads eight CSVs and prints the counts for each study. A missing or altered file stops the comparison. If you already have a complete collection, give its path to the second command.

This checks the published data. It does not run the original models, contact a business system or open the ZIP. The methods above explain how each set of records was produced.

## Download individual files

Three studies include a file named `decisions.csv`. One records 28 email decisions, another tracks 384 approval steps, and the third contains 6,160 routing decisions. Keep the files in separate folders so a later download cannot replace an earlier one.

Use a question to read the method or pick a file to open it directly. The numbers in parentheses count data rows. No sign-in is needed.

| Question | Folder | Files |
| --- | --- | --- |
| [Could a job be awarded twice?](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#approval-test) | `approvals` | [decisions (384)](https://emblelabs.com/assets/research/langgraph-approvals/decisions.csv) · [stopping points (96)](https://emblelabs.com/assets/research/langgraph-approvals/stopping_points.csv) |
| [Did the agent save the right ticket?](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#inbox-test) | `inbox` | [decisions (28)](https://emblelabs.com/assets/research/langgraph-inbox/decisions.csv) · [requests (28)](https://emblelabs.com/assets/research/langgraph-inbox/requests.csv) |
| [Which requests needed human review?](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#ticket-routing) | `routing` | [summary (24)](https://emblelabs.com/assets/research/support-ticket-routing/summary.csv) · [decisions (6,160)](https://emblelabs.com/assets/research/support-ticket-routing/decisions.csv) · [queues (154)](https://emblelabs.com/assets/research/support-ticket-routing/queues.csv) |
| [Did the right delivery arrive?](https://emblelabs.com/guides/purchase-order-goods-receipt?utm_source=github&utm_medium=referral#odoo) | `odoo` | [record (30)](https://emblelabs.com/assets/research/odoo/record.csv) · [events (5)](https://emblelabs.com/assets/research/odoo/events.csv) · [final (12)](https://emblelabs.com/assets/research/odoo/final.csv) |
| [Did a repeated email create another job?](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#n8n-vs-langgraph) | `retries` | [batches (16)](https://emblelabs.com/assets/research/n8n/batches.csv) · [late (16)](https://emblelabs.com/assets/research/n8n/late.csv) · [repeat history (13)](https://emblelabs.com/assets/research/n8n/repeat_history.csv) |
| [When did the phones peak?](https://emblelabs.com/tools/gp-phone-access?utm_source=github&utm_medium=referral#weekday-chart) | `gp` | [gp-phone-access-oct-2026.zip](https://emblelabs.com/assets/research/gp-phone-access-oct-2026.zip) · [gp-phone-access-oct-2026 (46)](https://emblelabs.com/assets/research/gp-phone-access-oct-2026.csv) · [gp-weekday-calls-oct-2026 (1,100)](https://emblelabs.com/assets/research/gp-weekday-calls-oct-2026.csv) |
| [Did practice rates move with the area average?](https://emblelabs.com/tools/gp-phone-access?utm_source=github&utm_medium=referral#missed-calls-study) | `matched` | [gp-missed-calls-sep-oct-2026 (44)](https://emblelabs.com/assets/research/gp-missed-calls-sep-oct-2026.csv) |

## Compare the records

* **Procurement.** Filter the approval decisions to order AWCB and step 3. The rules saved ACW, A and AC. A total tells you how many awards were active. Check the letters to see if anyone owns the same task twice. [Review the proposals](https://github.com/emblelabs/langgraph-approval-tests/blob/main/README.md#give-a-provider-four-proposals).
* **Routing.** [Check both directions at one desk](https://github.com/emblelabs/support-ticket-routing/blob/main/sampling/two-way/README.md). At the 95% calibration setting, 18 queues had 612 matching arrivals and missed 31 requests. These are disagreements with labels. The 6,160 rows are two approaches to the same 3,080 test requests. Keep the approaches separate when counting requests. [Read the routing method](https://github.com/emblelabs/support-ticket-routing/blob/main/README.md).
* **Reporting.** Rank Monday morning call traffic by percentage change and then by the number of extra calls. [See which four areas each method selects](https://github.com/emblelabs/gp-missed-calls/blob/main/monday/README.md).

## Save a study with Python

With Python 3.10 or later, save [fetch.py](fetch.py), [manifest.json](manifest.json) and [reproduce.py](reproduce.py) together. Open a terminal in that folder. Choose a new folder name for a download.

```sh
python3 -I -B fetch.py approvals ./sample
python3 -I -B fetch.py approvals ./sample --verify
python3 -I -B reproduce.py --study approvals ./sample
```

The first command requests just the two approval files from emblelabs.com and checks their sizes and SHA-256 digests before saving them to `sample/approvals`. The second checks the saved files offline. The third verifies them again and prints the approval results. Use the folder key from the table to choose a different study, or use `all` and a new destination to fetch all 17 files. The GP archive includes copies of its two linked tables. The check covers listed files and leaves archives closed.

## Scope and credit

Emble Labs produced these tests and analyses. They cover fictional orders and requests, local software runs, public test data and aggregate reporting. The results do not measure supplier performance on customer systems. The [source guide](../sources/README.md) gives versioned records for specific decisions. The [company page](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief) explains what we build.

The routing study uses [BANKING77](https://huggingface.co/datasets/PolyAI/banking77). The GP comparisons contain information from NHS England, licensed under the current version of the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Follow the linked studies for their sources and terms. This guide adds no license.
