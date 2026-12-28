# What did Emble Labs build for its own booking system?

Google Calendar offers times, reserves the slot and confirms the booking with the guest. We embedded the schedule on the Emble Labs site and wrote a separate Google Apps Script to alert the organizer. No AI model books the call.

[Replay a failed alert for three bookings](booking-replay/README.md). We tested every order of the three bookings under two faults and a clean run. In three of the 36 constructed cases, the simulated mail service accepted the expected number of alerts even though one booking was missing. The mail service and appointments were simulated.

[Emble Labs capabilities (one-page PDF)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/emble-labs-capabilities.pdf) · [Discuss a workflow with us](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#provider-brief)

For an AI example, [inspect six approval decisions](https://github.com/emblelabs/ai-agent-email-evaluation/blob/c58f3d3e90d09f08ef775ed17780a0753bcf7701/approval-review/README.md) from our fictional inbox. Extra checks prevented two unnecessary orders and blocked two genuine ones. We ran that experiment separately from this booking system.

## How we would score this reference

Emble Labs · December 27, 2026 · [Download the supplier worksheet and open Your review](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/enterprise-ai-vendor-evidence.xlsx)

| Provider or project | Client project? | User named? | Live use? | Measured result? | Next check |
| --- | --- | --- | --- | --- | --- |
| Emble Labs discovery calls | No | Yes | Yes | Yes | Who did the implementation? |

Emble Labs is both the builder of the integration and the team that uses it. We measured **one test booking**. That tells us little about higher volumes and nothing about time saved for a client.

## What you can verify

1. **Open the live schedule.** From [Enterprise AI agents](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral), choose **Book a 10-minute call**. On the [booking page](https://emblelabs.com/book?utm_source=github&utm_medium=referral), look for **Open in Google Calendar**. You can check the handoff without reserving a slot.
2. **Check what we observed.** In our [December 10 booking test](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#retry-results), one ten-minute slot disappeared while adjacent times stayed available. We received the guest confirmation and the separate organizer alert. Canceling the booking reopened the slot. The organizer’s alert is private.
3. **Inspect the failure case separately.** We ran [six local simulations](handover.md) with a mock calendar and mail service. In one run, the meeting moved back to 10 am while the last accepted alert still said 11 am. We have no evidence that happened on a live call.

## What to ask before a pilot

Can the agent change the right visit? Give each team [two fictional repair appointments](rfp/README.md). Move the projector visit, cancel it, then replay the original move request. Ask the team to show the printer appointment and the reminder still due to go out.
