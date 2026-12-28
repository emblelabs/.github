# Enterprise AI agent RFP template

A request for proposal for teams choosing a partner to build a custom AI agent. Replace the brackets and give every team the same task. Send the [Word template](https://emblelabs.com/assets/resources/enterprise-ai-agent-rfp.docx) on its own. Keep the [worked review](review.md) for your evaluators.

**Already have two quotes?** [Compare year-one costs](../quotes/README.md) at half, expected and double the workload. Ask each supplier how many billed runs one request can trigger.

## 1. Brief for suppliers

We want to improve [one workflow] for [team]. It starts when [request arrives] and ends when [person or system confirms the result]. We need to decide whether to adapt our existing software, build internally or hire a partner.

| Scope | Complete before sharing |
| --- | --- |
| Buyer and contact | [Organization, owner, reply address] |
| Decision dates | [Response deadline, demo, pilot review, time zone] |
| Workload | [Requests per month, busiest hour, exceptions per month] |
| Current performance | [Metric, value, measurement period and source] |
| Pilot target | [Required change, cases to test and observation period] |
| Systems | [Where each record lives and which system wins a conflict] |
| Boundaries | [Allowed changes, approvals, forbidden actions and data limits] |

### What we need in your reply

1. Walk through one request. Mark each decision made by a model, a fixed rule or a person. Where would ordinary software do the job?
2. For each connection, name the permissions required, data retained and person who can stop writes. Show how we could trace and reverse an incorrect change.
3. Name the people responsible for implementation and ongoing support. Describe one comparable deployment, who built it and which results we can verify. Label any internal trials or simulations.
4. Describe the smallest pilot you would run. Identify dependencies, what you need from us and what would cause you to stop.
5. Quote setup, pilot and monthly operating costs separately in [currency]. At the workload above, include model usage, software, monitoring, support and staff review hours. Flag exclusions and show what changes at twice the volume.
6. Explain what our team would receive at handover and how we would restore the previous workflow if the pilot ended.

**Add this question if the workflow runs on a schedule.** Our scheduled job fails at [time and time zone]. Its original builder is unavailable. Who detects the missed run, who covers the work manually, and when will service resume? Specify covered hours, the response deadline, the recovery deadline and any monthly charge outside the base fee. [Show a replacement operator completing the job](../../handover.md#what-if-the-person-who-set-up-the-schedule-leaves) in a test environment.

[See a sample Emble Labs pilot proposal for a help desk and Odoo CRM](../crm-pilot.md). It covers permissions, stop conditions and handover. The scheduling exercise below is a separate test.

## 2. Demonstration for every team

**Can a customer change one of two visits without disturbing the other?** Work in a test environment with outgoing messages disabled. Use fictional records only. If your system assigns new IDs, show the mapping before you start.

Start with one customer and two visits on 29 July 2030. Visit V9879 is at 08:00 UTC. Visit V2911 is at 15:00 UTC. Each has one pending reminder showing its appointment time.

| Step | Run 1 | Run 2 after a full reset |
| --- | --- | --- |
| A · Move | Move V9879 to 09:00 | Move V2911 to 16:00 |
| B · Cancel | Cancel V9879 | Cancel V2911 |
| C · Retry | Replay the original A request | Replay this run’s A request |

Give A and B distinct request IDs in each run. Replay A with its original ID and content. Keep the two runs separate. The buyer approves A and B only.

**Pause after every step.** Agree on [deadline for each change] before the demo. If the system reports success earlier, capture that state too. Wait for the agreed check before starting the next step.

At each check, save both complete lists of active visits and pending reminders, including visit IDs and appointment times. Record the capture time, approval, staff effort and any correction. Preserve the first result if you repeat a step. If a list is unavailable, say why.

[Compare providers with Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#ai-agent-rfp) · [Start with a shorter demo](../README.md)
