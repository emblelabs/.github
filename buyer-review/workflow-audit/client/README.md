# Can a workflow reject a bad answer before it reaches a buyer?

A supplier says ten units will ship by the deadline. How many will arrive by then? The answer is unknown. The order should stay on hold even if the price matches.

This example tests two read-only [Emble Labs tools](https://emblelabs.com/tools/handoff-audit#mcp). The [Python MCP client](https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/src/mcp/client/session.py#L1226-L1284) checks successful structured replies against each tool’s [declared output schema](https://modelcontextprotocol.io/specification/2025-11-25/server/tools#output-schema). With no schema, the client skips that check.

[Earlier run](baseline.json) · [Updated run](candidate.json)

Two local builds returned the same five observed results over Streamable HTTP using MCP 2025-11-25. Both reported server version 1.0.0. The Python SDK raised no errors for four deliberately altered copies under the earlier tool definitions. With output schemas present, the same SDK rejected all four copies. Only valid examples went to the local servers.

[Public check on December 30, 2026](public.json) · [Saved inputs and replies](fixtures.json) · [Check the offline run on GitHub](https://github.com/emblelabs/.github/actions/workflows/mcp-results.yml)

Emble Labs tested the same five fictional cases on the public service on December 30 and found matching results. Each test keeps the four altered copies inside the client. These are deliberate controls. We observed no malformed response from the service.

## Run the check

Use a fresh Python 3.12 environment. No model or API key is required. From this directory, install the three pinned packages and replay the recorded exchange. Installation requires internet access. The replay uses an in-memory HTTP transport. Leave real patient and purchasing data out.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python offline.py
```

The offline check uses one copy of each response. First it removes only the output schemas from the tool list. Then it restores them. It compares both outcomes to the saved local runs. The same controlled data reaches the Python client each time.

To check the current public service, run `.venv/bin/python verify.py --url https://emblelabs.com/api/workflow-audit`. This optional command sends five fixed fictional examples to Emble Labs. It does not use a model, credentials or a live ERP or booking system.

If you already run the service locally, replace the URL with `http://127.0.0.1:PORT/api/workflow-audit` and supply the actual port. Add `--baseline` only for a local copy of the earlier build without output schemas.

## Read the evidence

1. A clean schedule has four exclusive bookings. The custom example has three active entries and one cancellation. Two bookings compete for the same room, leaving one caller with an exclusive slot at the promised time.
2. The supplier's price is 25 cents below the revised unit price. Across twelve units that comes to $3 less. The edit triggers review. With prices equal, a dispatch promise leaves the shortage unknown. An arrival promise covering the required quantity passes the checked fields.
3. The script copies those replies in memory and introduces one error at a time. It removes room occupancy, turns cents into text, pairs a passing order with an unknown shortage, and claims an exclusive booking in a slot occupied twice. It uses the SDK's public `validate_tool_result` on the copies. The altered responses never travel over the network.

A successful current run reports five observations and four `rejected` controls. A successful baseline reports four `accepted` controls. Here, `accepted` means the SDK raised no schema error. No transaction was approved. Unexpected outcomes, missing schemas on the current service and incomplete exchanges cause a nonzero exit.

These checks catch specific inconsistencies. An invented but well-formed reply can still pass. [Recount the original records](https://github.com/emblelabs/.github/tree/86b03eb52cb16ac3715b3cf30f0bf3bdaab3e2fb/buyer-review/workflow-audit) for a separate check. The run makes no bookings, changes no orders and tests no live customer system.


## What to ask an integration firm

Ask the builder to show where the client reads the current tool list and what happens before a result triggers a write. A dispatch date with an unknown arrival and a hold is a valid answer. A reported match with the same unknown arrival should stop processing. A valid structure alone cannot confirm stock levels.

Emble Labs advertises output schemas to clients using the [June and November 2025 protocol headers](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports#protocol-version-header). Clients using the March 2025 format or sending no version header get the earlier tool list. Client implementations differ. The [n8n workflow](https://github.com/emblelabs/n8n-vs-langgraph-retries/tree/d168574bc8e2c7e6a75b4ac0ccd7f9217d0a57ca/n8n/workflow-audit) also checks saved expectations directly.

[Discuss an integration with Emble Labs](https://emblelabs.com/book?utm_source=github&utm_medium=referral&utm_campaign=workflow_contract)
