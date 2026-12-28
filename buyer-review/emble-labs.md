# What does Emble Labs use in its own operations?

[How we checked a software release](#release-check) · [What we built for booking](#booking) · [How to assess this reference](#how-we-would-score-this-reference)

**Comparing implementation partners?** Emble Labs built the integration below for our own team. For a customer reference, check which team wrote the integration and who reported the result. [Compare three named examples from other providers](references/README.md), [inspect all 19 source records](source-review.csv) or [compare first-year quotes](rfp/quotes/README.md).

For a technical evaluation, [check seven results against our data](data/README.md). The test records can show how we handle duplicate requests and corrections. They cannot establish a client's savings.

## Booking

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


## Release check

[Which download did you test?](current/README.md) The December 27 and 28 appointment kits each had seven files. One would accept the same response folder for both suppliers. Compare them offline or check the 17 published files across the appointment and help desk tools.

[Did the checks cover what changed?](release-coverage/README.md) We compared four later releases. Every one of our 237 staged checks matched the public version, but eleven new scripts had no recorded staging comparison. See what we required before releasing the next update.

**The download worked. The new exercise was missing.** On December 28, 2026 UTC, Emble Labs used coding agents to compare the appointment tool on our website with the instructions we published on GitHub. The original appointment checks still ran. Anyone trying to investigate a duplicate reschedule alert needed three more files.

| What a buyer would try | Old download | Rebuilt package |
| --- | --- | --- |
| Compare two appointments | Available | Available |
| Review the reschedule alert with staff | No worksheet | [Worksheet](../skills/ai-agent-supplier-test/references/alerts.md) |
| Run the crash exercise | No script or input | [Python replay](../skills/ai-agent-supplier-test/scripts/recovery.py) and [144 observations](../skills/ai-agent-supplier-test/assets/alert-polls.csv) |
| Compare all seven files against the approved source | Three matched, one had older instructions, three were absent | All seven matched |

**Who did what?** Coding agents inspected the catalog and the repository, identified the gap and prepared the repair. A script compared the files by name and contents. We changed our packaging process so a difference between the approved file list and the pinned source stops the build. We also checked the ZIP on a staged Vercel deployment. Passing the original appointment test alone would have missed this problem.

**How to check the record.** Compare [the previous four-file ZIP](https://emblelabs.com/assets/resources/ai-agent-supplier-test-b5cc61150669.zip) and [the seven-file comparison](release-files.csv). Each row shows the SHA-256 of the file inside the package and the corresponding [GitHub source at ef6f2be](https://github.com/emblelabs/.github/commit/ef6f2be3abc7f6514f1b6d8442fe250975b9e905). A blank digest means the file was missing. The [current discovery index](https://emblelabs.com/.well-known/agent-skills/index.json) identifies the version offered today. The [December 27 comparison archive](https://emblelabs.com/assets/resources/ai-agent-supplier-test-44b5d8b80607.zip) has SHA-256 `44b5d8b80607859a8a840b013ff633357fc3facaa0b78b6125b628e875b7f4cc`.

This was our own release. It establishes a packaging error and a verified correction. It tells you nothing about a customer's savings or whether an email reached an inbox.

[Open the supplier tools](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#evaluation-skills) · [Discuss an integration](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
