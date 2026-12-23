# Exit waits do not bound COM calls

A collector's 30-second process-exit wait starts after its COM work and finalizer
calls return. The failed reference captures therefore establish no observed exit
within that interval. They do not prove a permanent hang or identify the holder.

The optional lifetime observation records a monotonic timestamp before `ExitApp`
and uses only the remaining fixed 180-second interval after finalizers. Actual
sample times remain explicit when earlier work delays observation. A missing exit
request has a separately labeled fallback origin. COM getters, `ExitApp` and
pending-finalizer waits still depend on the existing outer phase deadline.
Increasing the process-exit wait does not bound those calls or prove recovery.

The [lifetime diagnostics](../../../../../../re/CadCampaign20261204/ReferenceNative/LifetimeDiagnostics/Handoff.md)
retain failed old/new-source comparisons. The [observation stage](../../../../../../re/CadCampaign20261204/ReferenceNative/LifetimeObservation/Handoff.md)
adds evidence collection only. Exact-owned process identity, actual normal exit,
forced-cleanup failure and independent source/control gates remain mandatory.
No native observation has been dispatched for this new stage.
