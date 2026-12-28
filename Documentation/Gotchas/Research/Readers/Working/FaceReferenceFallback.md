# One failed face record can discard an earlier owner

A successful first face record does not ensure the timeline uses that
owner. On a delete-patch-face training save a later candidate failed the
compact trailer check. The selection reader discarded the earlier result,
and generic handle scanning added SeedFeature to the direct parents.

Inspect the [complete return sequence](../../../../Changes/Research/Working/Offline/FaceOwners/DeleteFaceReferenceTrace.md).
Keep the dependency unresolved until the record boundary and selection
role are independently established. Taking only the first owner would
hide a possible second selection.
