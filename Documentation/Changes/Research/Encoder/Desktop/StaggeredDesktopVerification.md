# Staggering SOLIDWORKS editors and fresh verifiers

The desktop reader/writer can start a fresh verifier as soon as the editor that saved its input has exited. Other editors may still be saving independent parts. Each verifier opens a case-specific staged file in an initially empty, separately owned SOLIDWORKS instance. The saved bytes, configuration, original editor identity and confirmed exit time bind that reopen to its case. A delayed or unconfirmed process exit continues to block new launches.

Use `--native-schedule staggered` or `--native-schedule phased` with the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md). The phased schedule drains all editors before admitting fresh verifiers. Both schedules use the same CPU, physical memory and Windows commit reserve, launch spacing, native worker ceiling and before/after controls. Independent SDK comparisons can run alongside either native operation.

Measure throughput from fully verified trials divided by the entire campaign wall time, including preparation, startup, retries, checks and shutdown. Multiply by 3,600 to express the sample in trials per hour. Native session counts and utilization help explain differences. Rerunning the same depths and group sizes with the alternate schedule isolates the scheduling change. These measurements apply to the generated single-part workload on the tested desktop.
