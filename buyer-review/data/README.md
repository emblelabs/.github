# Download the data behind seven Emble Labs studies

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
* **Routing.** The 6,160 rows are two approaches to the same 3,080 test requests. Keep the approaches separate when counting requests. [Read the routing method](https://github.com/emblelabs/support-ticket-routing/blob/main/README.md).
* **Reporting.** Rank Monday morning call traffic by percentage change and then by the number of extra calls. [See which four areas each method selects](https://github.com/emblelabs/gp-missed-calls/blob/main/monday/README.md).

## Save a study with Python

With Python 3.10 or later, save [fetch.py](fetch.py) and [manifest.json](manifest.json) together. Open a terminal in that folder. Choose a new folder name for a download.

```sh
python3 -I -B fetch.py approvals ./sample
python3 -I -B fetch.py approvals ./sample --verify
```

The first command requests just the two approval files from emblelabs.com and checks their sizes and SHA-256 digests before saving them to `sample/approvals`. The second checks the saved files offline. Use the folder key from the table to choose a different study, or use `all` and a new destination to fetch all 17 files. The GP archive includes copies of its two linked tables. The check covers listed files and leaves archives closed.

## Scope and credit

Emble Labs produced these tests and analyses. They cover fictional orders and requests, local software runs, public test data and aggregate reporting. The results do not measure supplier performance on customer systems. The [source guide](../sources/README.md) gives versioned records for specific decisions. The [company page](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief) explains what we build.

The routing study uses [BANKING77](https://huggingface.co/datasets/PolyAI/banking77). The GP comparisons contain information from NHS England, licensed under the current version of the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Follow the linked studies for their sources and terms. This guide adds no license.
