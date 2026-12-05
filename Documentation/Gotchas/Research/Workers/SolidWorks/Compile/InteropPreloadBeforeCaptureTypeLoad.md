# Match the capture launcher's interop preload

The standalone compile audit initially supplied the installed interop assembly
only in `Add-Type -ReferencedAssemblies`. That invocation failed with
`ReflectionTypeLoadException` after both PowerShell parsers and source guards
passed. No compiler error code was reported. The known reference files existed.

Both canonical capture launchers load the interop assembly with `Add-Type -Path`
before compiling their CSharp source set. Adding the same preload to the audit
produced a successful compile of all 22 unchanged sources. Preserve that order
when reproducing this audit. Loading the managed interop metadata does not call
the CAD application's COM interfaces.

The original exception did not expose its loader exceptions, so its precise
inner cause remains unproven. This bounded comparison establishes the successful
audit configuration. It does not establish a native lifecycle or geometry fix.

[Failure evidence](../../../../../../re/CadCaptureDelivery20261204/Evidence/ApprovedCompileAttempt1/Receipt.json)
and [successful audit](../../../../../../re/CadCaptureDelivery20261204/Evidence/ApprovedCompileAttempt2/Receipt.json)
retain separate hashes and outcomes.
