# SOLIDWORKS finish dimension ownership

The public SOLIDWORKS reader binds shell thickness and chamfer distance to
their feature-owned D1 length. It uses the saved metre scalar when the
named record, an exact copy inside the same feature and the displayed
precision agree. Shell and chamfer attributes carry their respective
length names and omit extrusion end conditions and direction multipliers.

When the saved D2 is an owned angular dimension, the reader reports the
chamfer as distance-angle and retains the angle. If the measured layout
contains conflicting dimensions or lacks the evidence needed to resolve
its mode, the reader retains the native definition and raw record.
Shell orientation and general finish topology remain unresolved.

Use the existing public SDK or the [research CLI](../../../../../Tasks/ResearchCommandLine.md)
to read a part. No new settings or native application launches are required.

## Verification

The [retained evidence](../../../../../../re/solidworks/CatalogueEvidence/FinishOwners/Evidence.json)
binds the fixtures to controller bundles and independently reopened
SOLIDWORKS measurements. Run07 and Run11 cover four cases and 16 archives,
including baseline saves, edits and inch display. Each archived input
matched its checkpoint and accepted controller bundle. All 16 distances
and thicknesses matched the native observations, and all eight chamfer
angles matched. Each strict read produced identical neutral JSON on repeat.

The SDK process checks retain four independently measured input archives
and three disagreement controls. A length mirror or an angular scalar
change prevents the affected typed projection. A measured match does
not establish full native acceptance, a portable writer or complete
feature history.

The retained chamfer also checks the saved keyword stream before binary
dimension binding. The degree sign must classify the D2 text as an angle.
This check detected the encoding regression in `24e5fa5c5`. After restoring
the degree sign, all eight finish checks and both import orders passed.

## Bounded task register

A08c-FinishExtentOwnership is In Progress on project item
`PVTI_lADOFJcHKs4BtfoKzhSDqwI`. Stephen316 / Codex owns the decoder
repair on `codex/solidworks-end-condition-ownership` in [PR #627](https://github.com/TryUniCAD/Kit/pull/627). The two source
dependencies are the completed Run07 and Run11 controller captures.
Exit requires revision-bound length and mode comparisons, refusal
controls, current CI and configured approval. Native qualification
remains separate.
