# Assembly references can differ only in Unicode representation

Some native Spanish part names contain precomposed accented letters while
their pinned files use combining marks. Case folding alone missed them.
Compare NFC keys and keep the original manifest path for hash verification.
Ties cannot identify a unique source. A different turbo filename remains
unrelated even when both files describe turbo assemblies.

Restoring the links pushed the largest assembly over the original limit
with spaced JSON. Compact serialization and typed reconstruction preserve
the full [measured document](../../../../re/automation/Acceptance/CanonicalComponents/Evidence.json)
without relaxing the size limit.
