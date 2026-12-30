# Can a late message undo a decision?

Before you give an agent permission to change bookings or orders, ask the supplier to replay an old message after someone has corrected the record. Check the saved event IDs or the order total before you accept the result.

Emble Labs ran two exercises with fictional records. One replay brought a cancelled appointment back. In the other exercise a buyer edited a purchase order, cutting the remaining price decision from $6 to $3. You can check the public tools against the records below without connecting your calendar or purchasing system.

**What if an agent receives an incomplete answer?** [Check the client before giving it a purchasing or booking task](client/README.md). The trial removes a room count and pairs an unknown arrival with a reported match. You can replay it offline.

## Try it in n8n

[Import the workflow](https://github.com/emblelabs/n8n-vs-langgraph-retries/releases/tag/workflow-audit-v1) in a blank editor and run it manually. It sends six fictional cases to the [registered Emble Labs tools](https://registry.modelcontextprotocol.io/v0.1/servers/com.emblelabs%2Fworkflow-audit/versions/1.0.0) using the built-in MCP Client. Keep real records out.

In [the six recorded decisions](https://github.com/emblelabs/n8n-vs-langgraph-retries/blob/d168574bc8e2c7e6a75b4ac0ccd7f9217d0a57ca/n8n/workflow-audit/results.json), two cases pass and four need review. Look at P2. The supplier promises to ship on time. Can the buyer tell when the goods will arrive? Change only the promise from dispatch to arrival and leave the answer key alone. The workflow stops that case so a reviewer can inspect the change.

## Run the comparison

From this folder in a copy of the repository, run the checker with Python 3.9 or later. Keep [sources](sources/) beside [verify.py](verify.py). No packages, account, API key or customer files are needed.

```sh
python3 -B verify.py
```

The checker verifies four file hashes, recounts the saved records, then sends nine HTTPS requests to Emble Labs. The requests negotiate the protocol, list the tools and run six checks using only fixed example settings. The checker does not upload the records, follow redirects or write to either system.

| Clinic run | Active | Cancelled | Callers with exactly one unshared booking at the promised time |
| --- | ---: | ---: | ---: |
| First calendar export | 4 | 0 | 1 of 4 |
| Separate checked export | 4 | 0 | 4 of 4 |
| Cancellation and replacement | 4 | 1 | 4 of 4 |
| Old confirmation overwrites cancellation | 5 | 0 | 3 of 4 |
| Old confirmation leaves cancellation intact | 4 | 1 | 4 of 4 |

The order check expects $6 before the edit, $3 after it and a hold for buyer review. A complete run ends with `PASS six public checks, supplier decision held for review`. A failed request or a mismatch exits with an error. A connection failure leaves the live result unknown.

### Connect from an MCP client

[Review in VS Code](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522emble-workflow-audit%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Femblelabs.com%252Fapi%252Fworkflow-audit%2522%257D) · [Save and cite the offline test](../sources/README.md#would-a-buyer-see-a-match-if-only-the-shipping-date-was-known)

The link opens a configuration for review in desktop VS Code. Check the server name `emble-workflow-audit` and the address below before deciding whether to install. No local command, secret or patient file is needed. If your organization blocks desktop links, use the address below in an approved client.

Choose a remote server with Streamable HTTP. Enter `https://emblelabs.com/api/workflow-audit` without credentials. Opening this address in a browser can return HTTP 405 because a browser asks for a page with GET. Clients send POST requests. [Connection details](https://emblelabs.com/.well-known/workflow-audit.json)

| Tool | Example arguments | What to look for |
| --- | --- | --- |
| `audit_clinic_bookings` | `{"scenario":"blind"}` then `{"scenario":"guarded"}` | Compare C005’s saved times, slot occupancy and the cancelled count. |
| `compare_odoo_confirmation` | `{}` | The price difference falls from 600 to 300 cents. The tool holds the order for review. |

Use fictional inputs only. To check the saved records without sending requests, run `python3 -B verify.py --offline`. To exercise the comparison logic offline, run `python3 -B verify.py --self-test`. It accepts six matching responses and rejects 18 errors across the same six cases. Each case tests a wrong value, a conflicting text reply and an incorrect source link.

## Follow the two decisions

**Clinic.** The [calendar example](https://emblelabs.com/tools/handoff-audit#saved-bookings) shows why counting events fails. Two belong to C006 and C007 has none. In a separate, corrected calendar, the receptionist replaces event E005 with R005 for C005 at 17:15 UTC. Delivering the original confirmation again leaves four distinct callers and four distinct start times under either rule. Look up both event IDs in the [appointment snapshots](sources/appointments.json). Only R005 should be booked. This exercise assumes one room and one booking per slot. [Try the phone demo](https://emblelabs.com/clinic-phone-agent#physio-overflow).

**Purchasing.** In the [price example](https://emblelabs.com/tools/handoff-audit#buyer-price), twelve units originally cost $120. The supplier offers $126. Step 5 in the [decision log](sources/actions.csv) still displays a $6 change even though the buyer has already moved the order to $123. An approval for the original difference is stale. Step 6 records the scripted decision to apply the remaining $3. No stock arrived. The public checker stops before approval.

These comparisons test agreement with saved examples. They cannot establish how a supplier handles simultaneous edits, live integration permissions or customer outcomes. To evaluate an implementation, ask the team to repeat the exercise in a sandbox and export the resulting records.

[Discuss your workflow with Emble Labs](https://emblelabs.com/book?utm_source=github&utm_medium=referral)

## Source records

The local copies retain the original bytes. SHA-256 digests are pinned in [verify.py](verify.py).

- [Clinic calls](https://github.com/emblelabs/.github/blob/561b8b815a5609304c96f84766988a25f6fbe9da/buyer-review/clinic-handover/fhir/source/calls.csv), [R4 appointments](https://github.com/emblelabs/.github/blob/561b8b815a5609304c96f84766988a25f6fbe9da/buyer-review/clinic-handover/fhir/evidence/appointments.json) and [five counts](https://github.com/emblelabs/.github/blob/561b8b815a5609304c96f84766988a25f6fbe9da/buyer-review/clinic-handover/fhir/evidence/summary.csv) from the [local Medplum simulation](https://github.com/emblelabs/.github/tree/561b8b815a5609304c96f84766988a25f6fbe9da/buyer-review/clinic-handover/fhir).
- [Odoo 19 purchase actions](https://github.com/emblelabs/odoo-receipt-replay/blob/2ed741b15ff91b2896adb43e4c45cebe308ea78a/skills/odoo-supplier-confirmation/actions.csv) from the [supplier confirmation trial](https://github.com/emblelabs/odoo-receipt-replay/tree/2ed741b15ff91b2896adb43e4c45cebe308ea78a/skills/odoo-supplier-confirmation).
