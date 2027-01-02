# Recover gap claims without sessions

A normal gap wake commits its ledger claim and process session in one SQLite
transaction. The worker starts after that transaction commits.

On wake, the controller also checks for running claims without a session.
It requires the reserved `gap-progress` worker name and a matching registered
gap item and job kind. It ends the attempt with a receipt and holds the job
in `waiting_evidence`. This releases capacity for the next eligible job.

Run the normal [gap wake command](../DurableGapProgress.md#configuration-and-use).
Inspect the receipt and recovery event before deciding whether to submit new
work. Claims with a session still use the recorded PID and process creation
time. A sessionless claim supplies no process identity, so recovery sends no
process signal.

## Verification

A Windows process smoke with Python 3.14 used a private store and synthetic jobs.
A committed sessionless claim was held once with a receipt. An unrelated
active claim with the same worker label stayed intact. The next eligible gap
ran once. Killing a wake between claim and session insertion rolled back the
attempt. A concurrent wake also respected a live session owner, then recovered
the recorded session after that owner exited.
