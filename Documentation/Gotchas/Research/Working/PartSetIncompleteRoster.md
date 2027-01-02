# Missing manifests can hide unrelated body regressions

The part set used to stop at the first mismatch between the rankings
and the manifest roster. This blocked acceptance but skipped body checks
on the remaining supplied parts.

Keep the original ranking as the source inventory. Record missing entries
by hash and continue through the supplied children. Any missing entry
still blocks the entire verdict. A reported closure in the ranking alone
cannot qualify the set. See the [combined loss scenario](../../../Changes/Research/Working/Status/PartSetEvidence.md).
