# Shared repair reservation waits

During capture-priority repair, inspect `RepairQueue/Status.json`. Its
`waiting_for_shared_repair` flag now covers workers waiting for either a scope
owner or the cumulative call reservation lock. Each worker clears only its
own wait. After acquiring the reservation lock, the worker checks the source
and controller revisions before recording a call.

A queued batch no longer overrides a reported supervisor failure. The known
reader metadata limit still requires a matching session and queued batch.
The serial replay fixtures start with `--offline` to exercise the stored
programme before an explicit capture-priority resume.

Windows subprocess checks exercised lock release, pause, and source changes.
Only release wrote a reservation. The catalogue peer recovered the known
failure, held an unknown failure, and preserved both original receipts.
The weighted supervisor smoke used six fixture CPU slots, live memory sampling
and six overlapping workers. Linux queue verification remains pending.
These checks used no CAD sessions or provider calls.
