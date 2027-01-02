# Read a finite axis on a raised boss

`B08-JoinedAxisRead` extends the [generated joined part reader](GeneratedJoinedSolids.md) to a final [Top and Right intersection axis](../../../Construction/JoinedIntersectionAxis.md). The plate starts at the Front origin and the raised profile lies strictly inside it.

## Use

Call `convert.open_document(path)` on the generated part. For bytes, supply `source_format="solidworks.sldprt"`. Use `include_brep=False` for the editable design alone. Both reads retain the two independent blind depths in metres and the same constraints, names and selections.

The third timeline step has a `PlaneAxis` definition. Its ordered selections point directly to the Top and Right planes. `StartMm` and `EndMm` are the displayed line endpoints in millimetres. The raised extrusion remains the owner of the only body. Full reads derive the same trimmed ledge and single closed shell as the pair without an axis.

## Limits

The reader requires the 22-root generated history and [matching plane owners](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/PlaneWrapperSelection.md). It checks all four creation events and regenerates the ten uncompressed streams in order. A recognized join that fails the proof raises a format error in strict mode. With `strict=False`, it reports `sldprt.joined_unresolved` and exposes native identities without solved bodies or editable definitions. This scope excludes saved partitions, subsequent patterns, public writing and application lifecycle acceptance.

## Evidence

Windows SDK 7b99aaeb5b82c65f2f5897211e5a213321f90f86 recovered the two direct plane selections, axis and both metre depths through 32 JSON exports from 16 generated part archives at 3e3b67478207ffbbd5b283fc3da87de161d519ce. The endpoints matched the source vectors, the raised boss remained the body owner and calculated volumes and areas agreed exactly on Python 3.13.0 and 3.14.6. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

The [classic report](../../../../../../re/solidworks/measurements/2026/GeneratedAxisReadClassic01.json) and [modern report](../../../../../../re/solidworks/measurements/2026/GeneratedAxisReadModern01.json) bind each output to its input digest in the [classic](../../../../../../re/solidworks/measurements/2026/JoinedAxisClassic01.json) and [modern](../../../../../../re/solidworks/measurements/2026/JoinedAxisModern01.json) source records. Four dimensions and name combinations each used both driver units. All full reads had 11 faces, 12 loops, 24 edges, 48 coedges and 16 vertices. None of the 32 exports reported a diagnostic.

The [shared suite](../../../../../../tests/Convert/Solidworks/JoinedAxisRead) covers both projections, exact JSON restoration, ordered reference identity, the body owner and conflicts in plane selections, endpoint, keyword name and stream order.

The [first compatibility run](https://github.com/TryUniCAD/Kit/actions/runs/53272951113/job/164977718399) collected the stock assertion as an independent test and could not supply a document fixture. The assertion now runs from each read case under the [helper naming rule](../../../../../Gotchas/Ci/Testing/CheckPrefixCollectsHelpers.md). No read case or assertion was removed.
