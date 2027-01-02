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

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1030#pullrequestreview-6589087655) covered excerpts at `8007aa21327957b213632849cb7976bd65182476`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53274144641) passed at `1677557428696a4228b22fe91c8dba2a2febe67f`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/1677557428696a4228b22fe91c8dba2a2febe67f) is `1677557428696a4228b22fe91c8dba2a2febe67f`.

Both direct support references and finite endpoints on generated joined stock. All 32 Windows reads kept the raised boss as the body owner. Fourteen targeted Linux cases passed after moving the helper inside the intended test calls on 8007aa213279. No new SOLIDWORKS session, publication or catalogue qualification.

Linux call records for this scope (14 passed) · [TestReport-3](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455804176) · [TestReport-4](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456346202) · [TestReport-5](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455294829) · [TestReport-7](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455593490) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455992652) · [TestReport-13](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456342087) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456003714) · [TestReport-18](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456331417) · [TestReport-20](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455982023) · [TestReport-24](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456361103) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18456685404) · [TestReport-36](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455883693) · [TestReport-41](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455754690) · [TestReport-49](https://github.com/TryUniCAD/Kit/actions/runs/53274144641/artifacts/18455724249)
