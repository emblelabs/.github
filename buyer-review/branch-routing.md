# Who sees the request when an AI agent needs help?

**Emble Labs · Enterprise support integration · Odoo 19 lab · 28 December 2026**

A shopper ruled out Taman Indah and asked for Taman Jaya. Our routing model gave conflicting answers. In the first run, no one got a task. In the second, [activity 36](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/review/inbox.csv) put the shopper’s original Malay message in the reviewer’s queue. Both branch accounts could also read it.

**What this means for a buyer.** Ask the provider to open the request as the person who should handle it. Then ask them to open it as someone who should have no access. Our test passed the first check. If your branches require privacy from each other, this configuration fails the second.

## What Emble Labs built

We wrote the [routing logic](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/branch-check/route.py) and the [Odoo integration](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/review/review.py). The model came from [Qwen](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/tree/23749fefcc72300e3a2ad315e1317431b06b590a). All 40 shopper replies were fictional. This was a local experiment. We used fictional accounts and sent no messages.

* **Model input.** A local llama-server ran Qwen3-0.6B Q8_0. Each request included a branch question, the shopper’s reply and three options. We swapped the branch labels and asked again. The model never received the price lists, staff accounts or stock records.
* **Decision.** Code compared the two answers. Odoo replayed the saved decisions. We could change the handoff without asking the model again.
* **Staff records.** We read the saved tasks under three ordinary user accounts. [All three could read all 34 activities](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/review/visibility.csv) on the shared product, including the message, summary and assignee.

| What the model returned | What a buyer can verify |
| --- | --- |
| Same branch twice, 27 requests | The [original branch tasks and prices](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/saved.csv) stayed intact. |
| Different branches, 7 requests | One [assigned review activity per request](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/review/assignments.csv). Five shoppers had picked a branch. Two had rejected both. No price or reply was saved. |
| Clarification twice, 6 requests | No staff task or reply. The next customer interaction remains untested. |

[Compare 20 English and Malay pairs](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/branch-check/pairs.csv). In three pairs only one version reached a branch. This small set uses repeated scenarios and cannot predict performance for your customers.

## What would a pilot still have to prove?

A [public CRM procurement brief, page 42](https://epms.ppra.gov.pk/pdf?file=dGVuZGVyX2F0dGFjaG1lbnRzL0VQQURTX1JGUF9mb3JfRGV2ZWxvcG1lbnRfb2ZfQUlfQmFzZWRfTWFya2F6X0NSTV9mb3JfSVRfLV9WRi5wZGY%3D#page=42) asks how unresolved requests get an identifier, a category, a priority and a team. Our lab records an ID, a review activity type and one assigned user. “Normal priority” is text in a summary. We did not build priority scheduling or test that tender’s system.

Before a pilot, agree on who can read each record, who covers an absent reviewer and how long a request can wait. Test those rules with representative messages and the intended permissions. Measure the time to a human response and inspect what happens to the six requests still waiting for clarification. We measured neither staff response time nor resolution here.

[Reproduce the Odoo check](https://github.com/emblelabs/support-ticket-routing/blob/bec07f71bf2ccf796921a7ec8633fe3f51d9e0de/stock-check/review/README.md) · [Try the branch question](https://emblelabs.com/nancy?utm_source=github&utm_medium=referral#branch-test) · [Compare support workflows](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#ticket-routing) · [Book a 10-minute call](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
