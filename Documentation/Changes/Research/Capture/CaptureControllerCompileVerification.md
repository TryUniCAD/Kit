# Verify the integrated capture compile set

The integrated capture delivery compiled all 22 CSharp sources against the
installed interop assembly and parsed both capture launchers with PowerShell
5.1.26100.9818. The 22 CSharp sources and two launcher files matched their sealed
hashes before and after the audit. No CAD application or COM object was activated.
No documents, process inventories, mutexes or services were accessed.

The first approved audit reached `Add-Type` and failed with
`ReflectionTypeLoadException`. Its private diagnostics and filtered failure
receipt remain preserved. A one-line audit correction preloads the interop
assembly before compiling source, matching both existing capture launchers.
The second actual audit passed. The original loader's inner cause was not
captured, and this result establishes no native shutdown fix or CAD acceptance.

Run `re/CadCaptureDelivery20261204/Tools/CompileOnly.ps1` with `-Root`,
`-InteropAssembly` and an unused `-Output` file. The source root must contain the
exact reviewed compile roster and source files. Keep licensed interop assemblies
outside repository checkouts. Source transfer or remote execution requires its
own authorization. This audit never starts the collector's owner methods.

[The revision-bound receipt](../../../../re/CadCaptureDelivery20261204/Evidence/ApprovedCompileAttempt2/Receipt.json)
records the source closure, user approval, original failure, repaired audit and
metadata-only result retrieval. Native qualification remains a separate gate.
