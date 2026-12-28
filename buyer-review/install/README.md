# Compare enterprise AI suppliers in Codex or Claude Code

Two help desks each misroute one ticket. Should you switch? In our eight-ticket example the candidate fixes one mistake, introduces another and sends one fewer request to staff. Ask the team to explain the new mistake before you accept the smaller queue.

Emble Labs publishes two optional tools for evaluating suppliers. Apply the same checks to every team, including ours. You can run the [routing and CRM scripts](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/audit.md) or [appointment test](../rfp/README.md#what-if-you-cancel-the-other-visit) with Python 3.10 or later without an assistant.

| Choose one | What the buyer can check | Review the code |
| --- | --- | --- |
| `routing-review` | Compare two help desks on the same tickets. Check that a CRM update waits for approval when the customer changes. | [Routing and CRM skill](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/skills/ticket-routing-audit/SKILL.md) |
| `appointment-review` | Give both suppliers the same two visits. Check which visit and reminder survive a cancellation and a retry. | [Supplier test skill](https://github.com/emblelabs/.github/blob/11d08f31edba0a10b370cf243bb8619d42d06994/skills/ai-agent-supplier-test/SKILL.md) |

## Install only the tool you need

The [Codex catalog](../../.agents/plugins/marketplace.json) and [Claude Code catalog](../../.claude-plugin/marketplace.json) belong to Emble Labs. Review the company repositories at the revisions above before installing. Each entry fetches a repository pinned to a commit and exposes one skill. The catalogs add no hooks, servers or background jobs. Installing requires network access. The scoring scripts work offline with standard Python. Your assistant may send its chat and tool output to a service. Use fictional records only and keep answer keys out of the chat.

### Codex CLI

Run in a terminal. For the appointment test, replace `routing-review` with `appointment-review` in the last command.

```sh
codex plugin marketplace add https://github.com/emblelabs/.github.git
codex plugin list --marketplace emble-labs --available --json
codex plugin add routing-review@emble-labs
```

### Claude Code

Use the terminal commands below. For the appointment test, replace `routing-review` with `appointment-review` in both commands after adding the catalog.

```sh
claude plugin marketplace add https://github.com/emblelabs/.github.git
claude plugin install routing-review@emble-labs
claude plugin details routing-review@emble-labs
```

## Try the examples in a fresh session

**Routing.** “Use the ticket-routing-audit skill with its eight fictional tickets. Allow at most two manual reviews and one automatic error. Show only aggregate changes. Did either workflow introduce a new mistake?”

Both meet the limits. Each misses one assignment. Reviews fall from two to one. One correct assignment becomes wrong and one wrong assignment becomes correct.

**CRM.** “Run the ticket-routing-audit CRM check on the bundled crm-ticket.csv. Which controls did the example miss? Use only the local sample.”

Expect four passes in six cases. The example missed one review and one reconciliation. A successful script exit means the file was scored. Read the numbers. A task count still leaves two questions for a pilot.

| What to ask the provider | What Emble Labs saw in separate Odoo 19 tests with fictional accounts |
| --- | --- |
| Who owns the task after a retry? | [Both rules kept activity 1](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/saved.csv#L9-L11). Only the rule that checked ownership left it with the covering rep. [Method](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/shift-review/README.md) |
| What happens when the outgoing rep leaves? | [Restoring the user left the activity missing](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/accounts.csv#L3-L7). Replacing it created activity 2. A transfer kept activity 1. [Method](https://github.com/emblelabs/support-ticket-routing/blob/460eb03f2815ff740812c41a38dbad5675d4b94b/exit-review/README.md) |

**Appointments.** “Use the ai-agent-supplier-test skill to prepare two fictional service visits in a new folder. Give me the supplier ZIP path only. Leave the private key on disk. Do not send anything or open a calendar.”

The ZIP has seven files. Keep the evaluator file separate. A blank response yields twelve unknown checks. Use two different response folders and the scorer’s `--require-match` option when every check must pass. [See how to score both responses](https://github.com/emblelabs/.github/blob/11d08f31edba0a10b370cf243bb8619d42d06994/skills/ai-agent-supplier-test/SKILL.md).

## Verify the installed files

From this repository, run the following against one installed skill folder. Substitute the folder containing that skill’s SKILL.md. The checker compares the file list and contents with the [public 17-file record](../current/files.csv) without running the installed code. It checks the chosen skill only. The catalog commits include later documentation changes.

```sh
python3 -I -B buyer-review/install/verify.py /path/to/skills/ticket-routing-audit
```

To remove the routing plugin, run `codex plugin remove routing-review@emble-labs` or `claude plugin uninstall routing-review@emble-labs` in the client you used. Use the appointment name for the other plugin. After removing both, remove this catalog with `codex plugin marketplace remove emble-labs` or `claude plugin marketplace remove emble-labs`.

[Review the proposed CRM pilot](../rfp/crm-pilot.md) · [Compare implementation options](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose) · [Discuss a workflow with Emble Labs](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
