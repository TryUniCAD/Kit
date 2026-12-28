# A folder replay can change without changing the finding

The folder worker moves refused sources out of the finding before writing
the decision. A comparison of finding hashes alone misses new manager
observations on those sources. A scheduler exercise retained two refusals
and zero contributing records in both attempts. The second attempt added
two manager replays and kept the same finding hash.

Inspect [changes to refusal rows](../../../../Changes/Research/Working/Offline/FolderDiagnostics/FolderRefusalChanges.md)
by source digest before describing the attempts as equivalent. Preserve
the original decision hashes for the complete reports.
