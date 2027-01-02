from dataclasses import replace as ReplaceValue

from pytest import mark as MarkTests

from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from tests.Convert.Solidworks.OffsetEdits.RestoreOffEdit import RestoreOffEdit
from tests.Convert.Solidworks.PocketEdits.AssertPocket import AssertPocket
from tests.Convert.Solidworks.PocketEdits.ReadPocketEdit import ReadPocketEdit
from tests.Convert.Solidworks.PocketReading.CheckPocketBody import CheckPocketBody
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import KPocketCases


# individual edits must survive source removal before a combined change and exact restoration of the original projection
@MarkTests.parametrize("Label", tuple(KPocketCases))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestPocketEdits(Label: str, Quick: bool, Geometry: bool) -> None:
    Original = ReadPocketEdit(Label, Quick, Geometry)
    Before = Original.to_json()
    Model = KPocketCases[Label]
    Preview = PreviewPart(Original)
    CheckPocketBody(
        ReplaceValue(Original, brep=Preview.Model, bodies=Preview.Bodies),
        Model,
        Model.BlindDepth,
    )
    Initial = {Entry.id: float(Entry.value.value) for Entry in Original.parameters}
    Baseline = EditPartSizes(Original, Initial)
    Stock, Cutter = Original.parameters[0].id, Original.parameters[-1].id
    Taller = Model._replace(StockDepth=21.625)
    First = RestoreOffEdit(
        Original, EditPartSizes(Original, {Stock: Taller.StockDepth})
    )
    AssertPocket(Original, First, Taller)
    Deeper = Taller._replace(BlindDepth=Model.EditedDepth)
    Second = RestoreOffEdit(Original, EditPartSizes(First, {Cutter: Deeper.BlindDepth}))
    AssertPocket(Original, Second, Deeper)
    Target = Model._replace(
        StockDepth=25.25,
        BlindDepth=22.125,
        Radius=4.625 if Model.RadialMode else Model.Radius,
    )
    Changes = {Stock: Target.StockDepth, Cutter: Target.BlindDepth}
    if Model.RadialMode is not None:
        Changes[Original.parameters[1].id] = Target.Radius * (
            2 if Model.RadialMode == "diameter" else 1
        )
    Edited = RestoreOffEdit(Original, EditPartSizes(Second, Changes))
    AssertPocket(Original, Edited, Target)
    Snapshot = Edited.to_json()
    Reset = RestoreOffEdit(Original, EditPartSizes(Edited, Initial))
    assert Edited.to_json() == Snapshot and Original.to_json() == Before
    assert Reset.to_json() == Baseline.to_json()
    assert PreviewPart(Reset) == Preview
