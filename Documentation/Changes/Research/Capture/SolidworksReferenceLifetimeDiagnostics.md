# Reference lifetime diagnostics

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
retention. No CAD process was launched. The committed candidate `a56f004f6bc805760d1886fa34819861062dfddc`
compiled with all 28 current source pins. Its explicit interface-failure negative
and known-good offset positive completed finalizers but still required forced owned
cleanup. The positive completed native measurements and healthy controls first.
An immutable `0153f4d4cf9bdbab4be3dd10ef8d44d6348d3f2f` comparison,
with its original 27 pins, also passed those measurements and controls before the
same shutdown failure. These outcomes do not establish a source-specific cause.

The [separate lifecycle packet](../../../../re/CadCampaign20261204/ReferenceNative/LifetimeDiagnostics/Handoff.md)
retains all three failures. Native dispatch is stopped pending evidenced recovery.
The fixed 30-second exit wait cannot distinguish delayed normal shutdown from
permanent failure. A bounded 180-second observation is only an undispatched
proposal; neither garbage collection nor a longer wait has established native
cleanup acceptance.
