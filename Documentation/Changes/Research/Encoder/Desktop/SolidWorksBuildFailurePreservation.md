# Preserve SOLIDWORKS build failures through document cleanup

Configured native research capture now preserves an original build or units exception when document cleanup also fails.
The existing timing receipt keeps that exception in `failure`.
The separate `document_cleanup_failures` field records cleanup exception text and stacks.
The worker also writes each document cleanup failure to standard error.
This field is null when no document cleanup failure was recorded.

The typed builder, units wrapper and legacy recipe builder use the same failure-cleanup boundary.
Their normal document close and successful capture behavior is unchanged.
No command or configuration change is required.
Read the timing receipt before attributing a native exit to a particular API operation.
A cleanup stack does not identify the original operation.

## Evidence and limits

The [CF3 diagnosis](../../../../../re/automation/Acceptance/CfThreeNativeFailure/Diagnosis.md) preserves exact receipt hashes and confidence limits.
Its failed author process exited with code 1 after healthy before-controls.
The retained stack begins at `GetPathName`, called by cleanup inside the builder's catch.
That exception replaced the original build exception.
Two separate owned-registration timeouts do not establish the same cause.

The existing native compiler integration checks compile the complete capture sources against the registered interop assembly.
At `f492f728d54eed1654a4b4318cd30d9dd3f52e1e`, the existing compiler-bound diagnostic process check passed in 3.70 seconds.
It compiled the complete capture source and published the timing receipt with `document_cleanup_failures: null`.
The process did not launch or attach SOLIDWORKS.
The [process record](../../../../../re/automation/Acceptance/CfThreeNativeFailure/CompilerBoundary.json) retains source hashes, the receipt and execution limits.
That check does not exercise a failed native build followed by failed document cleanup.
The native owner is running a separate continuous programme on frozen source.
Owner-controlled failure reproduction remains pending until that workload drains.
Current-head PR checks, configured approval and merge-group acceptance remain separate requirements.

This change repairs diagnostic loss.
It does not establish a native crash cause, crash prevention, decoder qualification or CAD conversion acceptance.
The production support boundary is unchanged.

## Related information

- [Document cleanup masking](../../../../Gotchas/Research/Workers/SolidWorks/Diagnostics/DocumentCleanupMasksBuildFailure.md)
- [Failed-phase diagnostics](SolidWorksFailureDiagnostics.md)
- [Automation register](../../../../Reference/Research/AutomationSteps.md)
