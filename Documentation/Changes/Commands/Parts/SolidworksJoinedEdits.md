# Move and resize a plate and its raised boss

## Usage

Use the SDK with the [generated rectangular join](../../Solidworks/Inspection/Parts/Curves/GeneratedJoinedSolids.md). A full read and a design-only read can both supply the initial model. The following example changes both end positions and the upper footprint of the disclosed D01X model.

```python
from convert import open_document
from convert.api.EditJoinedPart import EditJoinedPart, PreviewJoined, ProjectJoined, RestoreJoined
from interchange.document.Models.DocumentModel import CadDocument

model = open_document("D01X.SLDPRT", include_brep=False)
baseline = ProjectJoined(model)
plate, boss = baseline.parameters
upper = baseline.sketches[1]
edited = EditJoinedPart(
    baseline,
    {plate.id: 12.5, boss.id: 17.0},
    Bounds={upper.id: (60.0, 16.0, 75.0, 27.0)},
)
loaded = CadDocument.from_json(edited.to_json())
preview = PreviewJoined(loaded)
volume = preview.bodies[0].topology.volume
original = RestoreJoined(loaded)
```

Depth updates use parameter IDs and **absolute millimetres from the same Front plane**.
The feature definitions and their D1 drivers retain native metres. Here the [exposed rise is 4.5 mm](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/JoinedAbsoluteEnds.md).
Bounds use sketch IDs with a tuple of left, bottom, right and top coordinates in millimetres.
Supply either mapping or both. The smaller rectangle must remain strictly inside the plate and its end must be higher. Simultaneous changes use the final shape, so both rectangles can move clear of the old plate in a single edit.

## Verification and limits

The initial projection requires an unchanged complete SDK read. It checks the source digest and compares a fresh read of the retained archive with the supplied document, including the solid if present. The source path is a caller-provided label. The internal locator comes from the part header.

The editable JSON has no retained archive, source geometry cache or measurement receipt. It keeps the original bounds, lengths, locator and time. On reload, Kit rebuilds the original part from these values, requires the original digest and checks the regenerated history and the current edit. Use an encoder that reproduces the original compressed archive. No fallback to retained bytes is available. The source digest identifies the original, including on edited designs. `RestoreJoined` returns the exact initial editable projection. The preview carries derived geometry and does not qualify a new native file.

## Evidence

Windows SDK 649a1492c076dbab93c42c04623611bf6b388530 used both reads of 16 archives from bde48c7a8f0501ecd9c9f4311a27bcea38e83aa1. All 128 depth, profile and combined edits restored their exact baseline JSON after reloading. All 64 full and design-only pairs produced identical edited and preview hashes. Maximum absolute differences below 2.33e-10 mm³, 1.46e-11 mm² and 1.14e-13 mm per centroid coordinate. Shared candidate execution is pending. No new SOLIDWORKS session, public file writing or native qualification.

The [Python 3.13](../../../../re/solidworks/measurements/2026/GeneratedJoinedEditsClassic01.json) and [Python 3.14](../../../../re/solidworks/measurements/2026/GeneratedJoinedEditsModern01.json) records identify the [input](../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsClassic01.json) and [second runtime input](../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsModern01.json) by JSON digest. Each input produced a plate-only depth edit, a raised-only depth edit, a new upper footprint and a combined relocation with both depths changed. Each runtime processed its own corresponding archives. Comparison used the two rectangular areas, their absolute depths and only the exposed portion above the plate for the upper volume and moments.

The [shared suite](../../../../tests/Convert/Solidworks/JoinedEdits) covers both reads, translation, simultaneous depth changes, independent shell measures, exact restoration, tampered original metadata, stale geometry and invalid driver identities.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1023#pullrequestreview-6588913905) covered excerpts at `7ab509c0e4f231b490aabf6611ef822abbf34b0b`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53268946099) passed at `b915be6391cdb79542501131fd113bdfd0a12bd4`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/b915be6391cdb79542501131fd113bdfd0a12bd4) is `b915be6391cdb79542501131fd113bdfd0a12bd4`.

Both driver depths and rectangular profiles on a generated joined plate and boss. 128 Windows edits restored their original design, with matching full and design-only previews. All nine targeted Linux edit cases and the API import boundary passed. No saved-source, native session, publication or catalogue qualification.

Linux call records for this scope (10 passed) · [TestReport-1](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453897009) · [TestReport-6](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453673853) · [TestReport-10](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453253737) · [TestReport-20](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453058916) · [TestReport-22](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18454760401) · [TestReport-25](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18454670063) · [TestReport-26](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18454446407) · [TestReport-30](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453782525) · [TestReport-42](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18453108791) · [TestReport-49](https://github.com/TryUniCAD/Kit/actions/runs/53268946099/artifacts/18454520977)
