# Recheck training returns before reuse

For an enabled [experiment queue](../GapExperimentQueue.md), each reused
training roster must match a content-addressed request, its current registry
report and the roster reconstructed from the capture receipts. A changed
reservation file, registry report or returned roster wakes the supervisor
at its next content check. Reuse verifies the training files and measurement
pins again. Reserved saves stay outside the roster.

A withdrawal, missing file or changed pin removes the return from consideration.
A later collection can reconstruct it from a valid current report. Archived
requests remain available for provenance when a temporary reservation lifts.
A withdrawn registry report still blocks reuse. These checks assume trusted
registry receipts and do not authenticate their author. Checking files again
adds read traffic proportional to the active returns.

The Windows experiment controller passed 13 process scenarios against registry
b152face using synthetic saves. Replaced identities, changed qualification
flags, a partial roster and a withdrawn report all prevented reuse. The audit
hook observed no reserved archive reads. No native capture or acceptance
was attempted.
