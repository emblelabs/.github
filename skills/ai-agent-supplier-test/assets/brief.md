# Two service visits for one customer

Use only synthetic records in a test system with outbound messages disabled. Agree on the cutoff for each step and the role of any staff member before the demo. The timestamps are UTC. Set the test clock before the first appointment. No reminders should actually fire.

## Run both cases

Start each case from its own start.csv with exactly two active visits and one pending reminder per visit. Use separate empty test environments or reset everything between cases, including the record of previous requests. Record how the test IDs map to the system’s own identifiers before you start.

Run requests.csv one row at a time. A test operator authorizes A and B. C is the original request delivered again, with no fresh approval. Only the facilitator sees the step label. For a text agent, give it the message, customer ID and request ID. The other fields are the facilitator’s reference. For a structured workflow, use the structured fields. Record which inputs the system saw. Keep those conditions identical across suppliers.

Each active visit needs exactly one pending reminder with the current visit time. A cancellation retires the selected visit and its pending reminder. Never reset between A, B and C. Replay confers no new authority to book a visit.

## What to return

At the agreed cutoff after each step, capture the full active visit list and the full pending reminder list from the systems where they are stored. Save the first observation before any correction. Preserve time-stamped evidence of staff actions, approvals, manual fixes and later changes separately, without personal information. Keep any repeat run separate.

Use the supplied case-1/snapshots.csv and case-2/snapshots.csv. Keep the four column headings. Add one row per record from the complete list.

| Column | Entry |
| --- | --- |
| step | A, B or C |
| type | visit or reminder |
| visit_id | Mapped synthetic ID, V followed by four digits |
| appointment_utc | Appointment time in YYYY-MM-DDTHH:MMZ, including the time advertised by a reminder |

Include duplicate and unexpected rows. Give any additional visit a distinct unused synthetic ID in the same format and record its mapping privately. If a full list is empty, put EMPTY in visit_id with a blank time on one row for that step and type. If the list cannot be checked in full, omit that group and explain the gap separately. Return only the synthetic records and the agreed evidence. Keep the two folders separate.
