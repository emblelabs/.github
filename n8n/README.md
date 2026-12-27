# Which AI drafts disappear when n8n removes duplicates?

Two emails mention E-101. F02 names two possible recipients for a building pass. F03 gives one name and a matching ID. Keep only the first email per employee and the clear request disappears.

Emble Labs replayed the six follow-up emails that reached the approval step in its [fictional inbox study](https://emblelabs.com/enterprise-ai-agents#inbox-test). We added an identical second delivery of F03. Each case ID stands in for a message ID.

[Download the inactive workflow](https://github.com/emblelabs/.github/raw/refs/heads/main/n8n/draft-replay.json) · [Read the workflow JSON](draft-replay.json) · [Inspect each delivery order](results.json) · [Compare two providers on the same requests](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)

[What happens in the ticket tracker?](../recovery/README.md) We followed two of these requests through approval, stopped the worker on either side of a write and inspected the saved records.

[Compare n8n with LangGraph across separate runs](https://github.com/emblelabs/n8n-vs-langgraph-retries). The fourth delivery includes a new message as well as a repeat. An empty output would fail that test.

## Try it

1. In an empty n8n workflow, [import from file](https://docs.n8n.io/workflows/export-import/) and choose `draft-replay.json`. Leave it inactive.
2. Select **Execute workflow**. Open the four end nodes to compare the emails each branch kept.
3. In **Six drafts plus one retry**, move F03 ahead of F02 and run again. Check which request survives for E-101.

| Key used in this batch | Drafts kept | Draft was expected | Should have asked or skipped |
| --- | ---: | --- | --- |
| Message ID | 6 | F03, F04, F09 | F02, F08, F11 |
| Employee ID | 2 | F04 | F02 |

**Try this in a vendor demo.** Ask the builder to replay a delivery, then send a different request for the same employee. Check which records survive. Finally ask what stops F08, a request for a parking map, from generating a pass.

The workflow uses n8n’s [Remove Duplicates](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.removeduplicates/) within one batch. Its [If nodes](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.if/) compare the stored action with a supplied answer key. It runs no model, calls no service and issues no passes. Distinct messages can still describe the same business request. Concurrent deliveries, retries across runs and real authorization require separate tests.

## Reproduce the three CLI runs

With Python 3 and a local [n8n 2.50.20 installation](https://docs.n8n.io/hosting/installation/npm/) on your path, run these commands from this folder.

```sh
python3 verify.py > replay.json
diff -u results.json replay.json
```

You can pass the path to the n8n executable as the first argument. The check uses the [n8n CLI](https://docs.n8n.io/hosting/cli-commands/) in a temporary database with diagnostics off. It compares the supplied order, valid drafts first and unrelated requests first. The employee key retained one, two and zero expected drafts respectively. The message key retained all three in every order. An empty diff means the item IDs and workflow hash match the recorded runs.

This example uses Emble Labs’ [AI Agent Evaluation with LangGraph and 28 Emails](https://emblelabs.com/assets/research/langgraph-inbox/results.json), follow-up records F02, F03, F04, F08, F09 and F11. We copied the ID, employee ID, message, action and expected action. The retry and ordering tests are additions for this example.
