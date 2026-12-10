# SOLIDWORKS routine shutdown recovery

An idle routine owner could remain alive after `ExitApp`.
The listener kept `UserControlBackground` enabled and did not publish an owned frame handle.
Its 30-second exit window then ended in forced cleanup and a catalogue refusal.

Routine shutdown now closes owned scratch documents through `CloseAllDocuments(true)`.
It records document counts and uses the ordinary final read-only control lifetime.
That path clears background control, quits the final document and requests application exit when necessary.
The retained shutdown receipt supplies the owned frame handle for the existing verified window-close fallback.
Normal exit has 60 seconds before that fallback and 30 seconds afterwards.
The parent allows 150 seconds for exit, bounded termination and receipt publication.

A forced cleanup remains a failure with exit status 72.
Recovery requires matching native process creation identities, completed owned termination and an unchanged unrelated-process inventory.
The run seals those receipts and switches subsequent attempts to fresh-process verification.
An active failed request keeps its existing bounded controller retry allowance.
Changed evidence, a live native owner, unrelated failures and another failed routine generation remain refused.
The original host configuration and accepted native receipts are not rewritten.

No additional configuration is required.
The existing catalogue resume command reads the private recovery journal.
Fresh-process captures continue to require their ordinary measurements and normal-exit evidence.
This change does not establish CAD conversion acceptance.

## Verification

The Windows process regression checks live-owner refusal, forced-cleanup recovery, peer preservation, changed identities and repeated-generation refusal.
It executes through the existing complete-suite test path.
The 67 distinct selected Windows compiler, transport, exit and source-pin cases have passing local results.
Initial dirty-pin, missing-package and temporary-root setup failures were corrected and rerun.
Exact commands and revision-bound results are retained in the capture run receipt.
Remote CI was unavailable for this delivery by the operator's instruction.

Implementation pin `9c6c94170f85c32bc5d7bcc4adb4733dac39a6a3` ran in a new isolated checkout.
Its real idle listener closed the final control and exited normally without forced cleanup.
The peer-process inventory stayed unchanged.
Its first capture batch and decoder job completed.
These observations verify the bounded operational repair, not an internal vendor cause or general CAD acceptance.

The retained original shutdown has no contemporaneous window inventory.
An add-in, save, licence or student-edition prompt is not a proven cause.
No unknown dialog or licence prompt is automatically dismissed.
Closing dirty owned documents through the supported API prevents the ordinary save prompt without a generic dialog clicker.

See [the routine background-lifetime gotcha](../../../../Gotchas/Research/Workers/SolidWorks/RoutineBackgroundShutdown.md).
See [the Windows probe temporary-root requirement](../../../../Gotchas/Research/Workers/Windows/AuthoringProbeTempRoot.md).
See [the Windows planning text-encoding requirement](../../../../Gotchas/Documentation/PlanningWindowsTextEncoding.md).
The [bounded planning observation](../../../../Planning/CaptureQueueObservation.json) retains the live task status and delivery scope.
