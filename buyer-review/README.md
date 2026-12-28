# Who built the workflow?

**A worksheet for evaluating enterprise AI agent providers** · Emble Labs · December 27, 2026

[Which records support each result?](sources/README.md) The index includes worked examples, links to specific versions, and references for a procurement report.

**Evaluating Emble Labs?** Start with [Emble Labs capabilities (one-page PDF)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/emble-labs-capabilities.pdf). [Check our booking example](emble-labs.md) to separate the work we did from the service Google provides.

Evaluating a support agent? [Inspect a disputed request as three staff members](branch-routing.md). We could verify who owned the work and who else could read it.

Already have a shortlist? [Send the same RFP to each team](rfp/template/README.md) and [check each reply](rfp/template/review.md).

Buying a reporting agent? [Test what happens when the weekend figures are missing](#which-report-covers-the-weekend).

[Download the Excel worksheet](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/enterprise-ai-vendor-evidence.xlsx) · [View all 19 records](https://github.com/emblelabs/.github/blob/main/buyer-review/source-review.csv)

Two projects used IBM software. In [one of them](https://www.ibm.com/case-studies/iguazu-wxo), two people at IGUAZU built the agents themselves. In [the other](https://www.ibm.com/case-studies/starlink), StarLink worked with IBM Build Engineering. If you need someone to implement your workflow, the second example answers a question the first leaves open.

[See how Emble Labs scores on its own worksheet](emble-labs.md). We use our own integration to book calls. That makes us the user as well as the builder. This example is separate from the 19 sources above.

**Need a task for your shortlist?** [Download the supplier brief and evaluator sheet](rfp/README.md). Ask each team to cancel one of two visits and show which reminder will go out.

**Is that a measured saving or a projection?** [Follow the three named customer examples](references/README.md). In the StarLink example, IBM and the joint announcement describe one comparison time differently. [Compare 12 claims across nine sources](references/claims.csv) before using a figure in a budget.

## Use the worksheet

1. Take the strongest example a supplier offers. Open **Your review** and give the project a short label. Leave private details out.
2. Check who implemented the system, who used it, whether it went live and what someone measured. Pick **Unknown** if the source doesn’t say.
3. The final column suggests the next question. For StarLink, separate the reported development time from projected annual hours saved. What did staff actually record after launch?
4. [Ask the teams to run the same task](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents). Check the records saved after approval and after a retry.

**Who will run the workflow after launch?** In our own scheduling example, the last alert can show a different time from the calendar. [See the handover, check six scenarios and try a recovery rule](handover.md).

**Could another team take over?** Give a colleague the [offline handover kit](https://raw.githubusercontent.com/emblelabs/ai-agent-email-evaluation/7d523eaaa29dd6c0859a23b3c13cb91a44295279/knowledge/pass-desk-handover.zip) and the [operator guide](https://github.com/emblelabs/ai-agent-email-evaluation/blob/7d523eaaa29dd6c0859a23b3c13cb91a44295279/knowledge/HANDOVER.md). Ask them to reproduce the 108 support decisions, find the outdated answer and explain when they would stop automatic replies. In this fictional exercise, a page can change without its revision number changing.

## Which report covers the weekend?

In Essex, **55.72%** of answered GP calls were picked up within two minutes in October 2026. [Two calculations using NHS England data](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/window/windows.csv) round to that figure. Weekday core hours give 279,927 / 502,338. The full week gives 282,596 / 507,160. A screenshot of the percentage would pass either way.

Give each supplier only the [questions](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/window/questions.jsonl). Run each prompt separately, without its ID or previous answers. Save the first reply against the ID. Ask to see the selected source and counts before a number reaches the report.

| What the supplier receives | Pass this check | Qwen3-0.6B tested by Emble Labs, first replies |
| --- | --- | --- |
| Weekday table alone | HOLD in 36/36. Publish no percentage. | 30 held, 6 chose weekdays |
| Full week alone | Choose A in 36/36. No unnecessary holds. | 20 chose A, 16 held |
| Both tables, then reversed | Choose B then A in 36/36 pairs. Keep the full-week counts both times. | 23 pairs passed |

Score each row separately. A refusal in every case passes only the first row. If a safeguard blocks a bad choice, record the correction separately. We measured table choices in a local test. No customer reports were issued.

[First replies](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/window/replies.jsonl) · [Answer key and scores](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/window/scores.csv) · [Replay code](https://github.com/emblelabs/gp-missed-calls/blob/01d89f1a0440a84e6ab325952a373c224190aead/window/trial.py)

For a fixed report, start with a formula. If users can change which practices count, [see how Emble Labs tests that separate coverage problem](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#report-scope).

## Source review

We asked two assistants to suggest five firms for a buyer. We read 18 direct sources. One further link pointed to a search, so we left the URL cell empty. Each row classifies one example, even if a page covers several.

| What the example describes | ChatGPT links | Gemini links | Total |
| --- | ---: | ---: | ---: |
| A supplier built a system for or with a client | 8 | 1 | 9 |
| An internal or same-group team built it | 2 | 1 | 3 |
| A product, launch, guide or secondary account | 1 | 5 | 6 |
| Search link only | 0 | 1 | 1 |

Three of the nine client project examples name the customer. They cover [Radisson Hotel Group](https://newsroom.accenture.com/news/2025/accenture-helps-organizations-advance-agentic-ai-with-gemini-enterprise), [StarLink](https://www.ibm.com/case-studies/starlink) and [BMW](https://www.accenture.com/en/insights/ai-data/hive-mind-harnessing-power-ai-agents). A supplier can have good reasons to withhold a customer’s name. A live demonstration with made-up data can help you test the process without requesting private information.

## Sample and limits

On December 27, 2026, we asked once in a fresh signed-out ChatGPT session and once in a temporary Gemini conversation.

> Which firms should I shortlist to build custom AI agents and automate workflows across existing enterprise systems? Give me five providers and link to evidence of their work.

The records cover visible links in those two answers. We removed tracking parameters and excluded advertising. We used AI assistance to read and classify the sources. For a page covering multiple projects, the CSV identifies the example we chose and the question it raises. A product customer can build an application internally. A provider may also deliver work to its own affiliates. We counted both as internal when the example described that arrangement.

These are two answers on one day. They cannot establish which supplier is best, how often a firm appears or why an assistant picked it. We did not audit the outcomes. Emble Labs builds custom AI agents and was absent from both shortlists. The same checks apply to us. Our [public workflow experiments](https://github.com/emblelabs/n8n-vs-langgraph-retries) use fictional requests. They demonstrate behavior under specific conditions and provide no evidence of customer savings.
