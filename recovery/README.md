# Did the AI workflow create the right ticket?

Emble Labs followed two fictional emails through n8n, a scripted approval step and a local Gitea ticket queue. Both emails mentioned the same employee. One asked for a parking map (F08). The second asked for a building pass (F03). An AI model proposed a pass for both.

We sent n8n the map email first, then two copies of the pass request. We tried two ways to remove duplicates. For each, we either accepted every remaining draft or ran a scripted review of the original wording before writing to Gitea.

| Keep one draft per | Accept every draft | Check the original email |
| --- | --- | --- |
| Employee ID | One ticket for the map email (F08) | No tickets |
| Message ID | Two tickets (F08 and F03) | One ticket for the pass request (F03) |

**Two queues contained one ticket. Only one was correct.** The titles were identical. The request IDs in the ticket bodies told us which email triggered each one.

The review held the map email for a person to check. It couldn't recover the pass request after employee grouping had discarded it. Grouping by message retained both emails but still needed review to catch the mistaken draft.

## What survived a restart?

For the next four trials, we kept message grouping and scripted review fixed. Each time we saved the approval for F03 in SQLite and started a separate worker.

For each retry policy, we stopped the worker just before sending a request in one trial. In a second trial, we stopped it after Gitea confirmed creation with HTTP 201 but before the worker saved the ticket number. We closed that ticket before retrying. **The receipt was empty in both cases.**

| What the replacement worker did | Stopped before sending | Stopped after Gitea saved ticket #1 |
| --- | --- | --- |
| Repeated the write | #1 open | #1 closed and **#2 open** |
| Looked for the request ID in open and closed tickets before deciding | #1 open | #1 closed, receipt recovered |

Each cell in both tables used a fresh private project. Gitea restarted before the retries and again before a separate client read every issue, including its body and state. [See all eight traces](results.json). Exit codes 71 and 72 mark the deliberate stops.

## What to ask in a vendor demo

Give the provider a request and an unrelated email about the same person. Ask to see the source of the saved ticket. Then interrupt the handoff twice, once before the tracker saves the ticket and once just after. Can the provider recover the first request and leave completed work closed in the second case? Suppressing every retry would lose the request that never arrived.

Next, keep the ticket and change the customer. In a [separate Gitea and Odoo CRM exercise](https://github.com/emblelabs/support-ticket-routing/blob/main/crm-handoff/README.md), a retry found the original task but missed an account correction. [Score the six cases yourself](https://github.com/emblelabs/support-ticket-routing/releases/tag/crm-handoff-v1).

## Scope

The [inactive n8n workflow](deliveries.json) receives only message IDs, text, predicted actions and employee IDs from [Emble Labs’ earlier LangGraph evaluation](https://emblelabs.com/assets/research/langgraph-inbox/results.json). We replayed two fictional messages in one order. The model and LangGraph did not run again.

The test used one worker at a time, immediate visibility, stable ticket bodies and a single page of results. Two workers could still both read an empty queue before either writes. No passes were issued. No customer outcomes were measured.

## Reproduce locally

We used Python 3.15, Git, Node.js 24.19.0, [n8n 2.50.20](https://docs.n8n.io/hosting/installation/npm/) and [Gitea 28.5.0](https://dl.gitea.com/gitea/28.5.0/) on an Apple silicon Mac. Verify the Gitea binary against its vendor checksum. From the root of a copy of this repository, run as a regular user.

```sh
cd recovery
python3 -B replay.py /absolute/path/to/gitea --n8n /absolute/path/to/n8n > replayed.json
diff -u results.json replayed.json
```

An empty diff means the recorded checks reproduced. The script uses temporary directories and a private Gitea instance on 127.0.0.1 with email, registration, SSH and Actions disabled. n8n uses a disposable database and no integrations. On the test Mac its CLI ran with network access denied. No hosted account or API key is required.

[Compare providers on seven more workflow tests](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents) · Emble Labs · December 27, 2026
