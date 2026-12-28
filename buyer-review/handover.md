# Who checks an enterprise workflow when the alert is wrong?

A meeting moves from 10 to 11 and back. The calendar shows 10. The last alert says 11. Which time does the organizer use?

**Open the original calendar event.** A notification can arrive successfully and still be out of date. Before hiring a team to build an AI agent, ask them to walk you through a failed notification. Have the person taking over the workflow find the right record without the developer's help.

## A working example from Emble Labs

We use Google Calendar to book our own discovery calls. Google handles the booking and guest confirmation. Emble Labs wrote a separate Google Apps Script to alert the organizer. It checks the calendar and remembers which start times it has already reported.

On December 10, 2026, we booked one ten-minute slot on that schedule. The slot disappeared while the adjacent times stayed available. We received both the guest confirmation and the organizer alert. Canceling the test booking reopened the slot. This was our own deployment. No AI model booked that call.

## How two different failures leave the same record

On December 27 we ran six local simulations against the organizer alert code. We replaced the calendar, mail service, clock and storage with test versions. No messages went out. Cases 2 and 3 begin with the same 10 am booking and end with the meeting back at 10 am.

| What the test did | Case 2 | Case 3 |
| --- | --- | --- |
| Move the booking to 11 am | Mail service rejects the alert | Mail service accepts it, then saving the alert history fails |
| Last time in the saved alert history | 10 am | 10 am |
| Return the event to 10 am and check twice | No new alert | No new alert |
| Last time the mail service accepted | 10 am | **11 am** |

The saved history cannot distinguish the two. Sending another 10 am notice would repeat the original in case 2 and correct the time in case 3. Successful acceptance by the mock service tells us nothing about delivery to an inbox. We haven't observed this failure on a live booking.

## A possible handover rule and its cost

We also tried a separate Python model. Before attempting an alert, it flags the event for review. It clears the flag only when the alert and the history update both succeed. If a step fails, the model shows which time was attempted and what the calendar says now. Further automatic alerts for that event pause pending review.

* This flags case 3, where the last alert may be stale. It also flags case 2, where no correction was needed.
* In case 4 the meeting moves again, to noon. The original logic sends the noon alert at the next check. The review rule holds it back until somebody acts. A team that cannot staff that review could make things worse.
* In case 5 the event disappears. The operator needs to verify the cancellation. An empty calendar search alone does not explain the disappearance.
* In case 6 a second appointment initially waits behind the failed send. On the next check that separate appointment still gets through.

[Try three separate bookings during a crash](booking-replay/recovery/README.md). Stop the worker just before the mail service accepts the change and again just after. Decide which alert needs review and which can proceed.

The review rule is an experiment. It is not enabled on the Emble Labs calendar. It assumes the initial flag can be saved. It does not implement a review screen, manual resolution or a delivery guarantee.

## How to test the handover with a supplier

| When | Responsible role in this exercise | Evidence to ask for |
| --- | --- | --- |
| Before automation | Business owner | Name the system that decides the final state. Set a deadline for someone to check unfinished work. |
| After a failed alert | Operator | Reopen the event. Check its current time and the last notice. Record any correction the organizer needs. |
| While alerts are paused | Calendar owner | Keep bookings in the calendar. Use a manual list to check affected appointments. Do not recreate the events. |
| Before resuming | Builder and operator | Reconcile every open item, restore the last tested configuration and repeat the move and return on fictional data. Agree who can restart. |

For a custom build, ask who gets the source, configuration, logs and instructions, who pays for connected services and who handles the next incident. Write the response window, access rights, scope and price into the agreement. Agree on the roles for your own team before relying on this process.

[See the Emble Labs workflow and booking tests](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#retry-results) · [Try the provider comparison](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#compare-agents)

## What if the person who set up the schedule leaves?

A booking and the alert about it are separate steps. Google Calendar can reserve a slot even if the script that tells us about it stops running. An incoming operator could still see the appointments and assume everything works.

[Google’s Apps Script documentation](https://developers.google.com/apps-script/guides/triggers/installable#restrictions) explains that an installed trigger runs as its creator. A second editor can miss the first account’s trigger entirely. A [team using n8n with a shared mailbox](https://community.n8n.io/t/how-to-move-away-with-personal-credentials-for-outlook/307002) raised a related question about an individual's connection. Check who owns the schedule **and** the connections it needs.

**A handover test to put in a supplier brief**

Use a separate test calendar, a fictional event and a local record of attempted notifications. Disable live delivery. Ask the original operator to leave the demonstration after recording the old schedule and how to retire it.

| Ask the replacement operator to show | Keep this evidence |
| --- | --- |
| Wait for the next scheduled check. Avoid pressing Run. | Expected and actual start, the executing test account and one run ID. |
| Follow the event through each connected step, including an approval if required. | One event ID, its current time, one simulated alert and the saved state. |
| Check the old schedule from an account with visibility into it. Repeat with the same event. | Evidence of retirement and no second alert. Leave the old schedule unverified if nobody can inspect it. |
| Withhold one scheduled check in the test system. | Who noticed, when that person responded, who handled the missed work and when service resumed. |

This is a proposed acceptance test. We have not transferred the live Emble Labs schedule. The [original booking observation](emble-labs.md#what-you-can-verify) and the simulated cases above answer different questions. [Compare the price of support after launch](rfp/quotes/README.md).

## Check the data yourself

Read [the 23 observations](calendar-checks.json). Each scenario starts fresh. A, B and C are 10 am, 11 am and noon for one fictional meeting. D is a second meeting at 1 pm. The simulated checks are five minutes apart. There is no estimate of how often these failures occur.

Save [compare_alerts.py](compare_alerts.py), [test_alerts.py](test_alerts.py) and the JSON file together. With Python 3.10 or later, run these commands in that directory. No credentials or packages are required.

```sh
python3 -B test_alerts.py
python3 -I -B compare_alerts.py
```

The program first checks that the small model reproduces all recorded attempts, simulated acceptances and saved times. It then shows which notifications the proposed rule would hold. In each manual check, the three values identify the event, attempted time and current time. The private Apps Script is excluded. The replay covers these six cases only.
