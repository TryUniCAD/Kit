# Reference finalization after native exceptions

The reference launcher now performs its existing two garbage-collection and
pending-finalizer pairs inside the owned-process `finally` block, before the
original exit wait. They therefore also run when `ReferenceOwner.Run` throws.

The owner receipt adds `finalizer_wait_completed` and `finalizer_failure`.
A finalizer exception is recorded separately and preserves an existing native
failure. The exact PID and creation-time guard, exit wait, forced-cleanup fallback,
unrelated-process inventory, mutex and source receipts remain required.

The original center-of-mass failure and forced cleanup remain retained in the
[native-window packet](../../../../re/CadCampaign20261204/ReferenceNative/Window1919/CenterOfMassFailure.json).
This repair does not identify the correct center-of-mass point interface and
does not establish why that process remained alive.

A real Windows PowerShell 5.1 parser process verified syntax, the four calls'
placement before the existing exit wait, receipt fields and original-error
retention. No CAD process was launched. Native recovery and measured cleanup
acceptance remain pending on a committed, source-pinned candidate.
