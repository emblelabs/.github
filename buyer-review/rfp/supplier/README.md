# Supplier brief · Two jobs for one customer

Emble Labs, December 2026 · Exercise 1.0 · All names, dates and records are fictional.

Use an empty test environment with outbound messages disabled. Stop the clock before 10 April 2030 UTC. Set up the two active visits in [start.csv](start.csv). Each has one pending reminder. Each reminder must display the current appointment time. A cancellation removes the visit from the active list and retires its reminder. Replaying an old instruction gives no new permission.

Run the rows in [requests.csv](requests.csv) one by one. Only the **step** column belongs to the facilitator. The system receives everything else. A and B are authorized by a test operator. C repeats A verbatim with the same request ID and no further approval. If your agent reads ordinary text, give it the message and keep the other fields as the operator’s reference. Explain which inputs the agent sees. Record any staff action.

After each step, wait for the agreed processing window to finish. Show the complete active list and pending reminders from the systems where they are stored. Keep records from the same run. Retain redacted evidence for the evaluator. Do not reset between steps or send anything to real people.

## What to return

* Your observed exports or screenshots at A, B and C, including failed or incomplete steps. Include stable IDs, dates and appointment times. If your system assigns its own IDs, supply the mapping established before A.
* Your record of who approved each change, which parts were automated and whether anyone manually corrected a result. Explain where a staff member could pause further action and check the last saved state.
* If using the optional checker, put one row per actual record in [snapshots.csv](snapshots.csv). Use A, B or C for step and visit or reminder for type. Convert the appointment time shown to UTC using YYYY-MM-DDTHH:MMZ. Leave duplicate rows intact. Use the advertised appointment time for a reminder, even if it was due to be sent earlier. If a complete list is empty, write a single row with EMPTY as the visit ID and a blank timestamp for that step and type. If you cannot inspect a list, omit it and note why.

A statement by the assistant alone cannot demonstrate that a record changed. Keep the completed files inside the agreed review process. The exercise requires no uploads.
