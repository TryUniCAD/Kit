# Nested mate ownership can outlive a filename collision

The same filename, configuration and document type can occur in more than one parent definition. The previous nested reader required a unique definition before it checked the owning occurrence. A repeated filename could therefore reject a mate list even when the owner, occurrence name, reference number and feature ID identified one child.

Keep each occurrence under its actual owner. Intersect the possible definitions using every mapped parent reference. Fail on contradictions and ties. Picking the first filename match could attach a valid mate to a different part. Recovering a mate path does not prove that the linked part was loaded.

Case folding the part configuration would allow a child requesting `shared` to resolve to a part selected as `Shared`. The part loader requires the exact name. Apply the same rule to nested part definitions even when component loading is deferred. Filename matching retains its Windows normalization.

See [the reader change](../../../../../Changes/Solidworks/Inspection/Assemblies/NestedMateOwners.md) and [the paired archive inputs](../../../../../../tests/Convert/Solidworks/Assembly/NestedInputs.py).
