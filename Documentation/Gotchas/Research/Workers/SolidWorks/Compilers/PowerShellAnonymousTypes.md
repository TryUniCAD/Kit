# Separate PowerShell compiler assemblies can collide on anonymous types

Expected: two Add-Type calls with different public type names compile independently in one process.

Observed: the draft selector integration process compiled the native harness, then rejected the probe with TYPE_ALREADY_EXISTS for the generated anonymous type <>f__AnonymousType0`2. Both assemblies used a LINQ query with a let projection. The first run retained two successful installed-interop compilations and one failed selector probe in 11.07 seconds. No CAD application started.

Workaround: build the probe's independently authored corner arrays with explicit loops, without generated anonymous types. Keep the actual selector/configuration refusals and compiler errors enabled. All three process checks then passed in 10.18 seconds. The failure and corrected JUnit receipts are retained separately in NeutralDraftCompiler20261205 and NeutralDraftCompilerRepair20261205 on the local research run volume.
