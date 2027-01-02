# Capture native code findings

SOLIDWORKS capture sources now convert COM references through the shared `NativeCast` and `NativeAs` helpers.
Sketch owner and revolution probes record COM, cast, state and argument failures explicitly.
Any other exception now stops the capture instead of becoming a recorded probe result.
Recorded native failures share one list of exception types in `NativeAttempt`.
Boundary selection now counts the COM refusals it skips, and each phase prints the totals to its log.
An attachment observer failure still leaves the attachment result unchanged for I/O, access, COM, state and argument errors.

The attachment diagnostics collector is not part of this delivery.
Its [design and investigation](../../../../re/automation/Operations/CaptureGuard/RotAttachment.md) remain here.
