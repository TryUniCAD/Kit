# PowerShell cleanup crosses compiler and exception boundaries

Expected: cleanup handling compiles on the retained Windows PowerShell 5.1 host and preserves a known operational cleanup error supplied by its callback.

Observed during PR #529 verification: the host's `Add-Type` CodeDOM compiler rejected C# exception filters (`when`) before any native launch. Replacing them with explicit typed catches compiled, but the real concurrent telemetry process check then exposed `System.Management.Automation.RuntimeException` around the callback's `System.InvalidOperationException`. The original peer output unwrapped that chain and hid the wrapper type; it now retains the complete exception chain in its failure JSON.

Use C# 5 compatible typed cleanup catches. Preserve the observed PowerShell runtime wrapper only when its inner exception belongs to the same explicit COM, validation or filesystem cleanup families. Rethrow unrelated wrappers and unexpected runtime failures. Do not add a PowerShell assembly reference solely to catch its wrapper. Keep the primary/cleanup aggregate assertions intact.

The final real telemetry process proof compiled the complete source, ran eight independent writers and preserved 640 records, file-lock failure, truncated-tail refusal, primary/log failure and cleanup failure, with all owned exits confirmed in 14.23055 seconds. No native CAD application was launched. The earlier callback fixture does not establish retained-native document cleanup acceptance; that remains separately measured work. [Integration entry](../../../../../Changes/Research/Supervisor/Catalogue/Integration/CatalogueLifecycleUnion.md).
