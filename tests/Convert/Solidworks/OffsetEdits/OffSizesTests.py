from pytest import mark as MarkTests

from convert.api.EditPartSizes import EditPartSizes
from tests.Convert.Solidworks.OffsetEdits.PreviewOffEdit import PreviewOffEdit
from tests.Convert.Solidworks.OffsetEdits.ReadOffEdit import ReadOffEdit
from tests.Convert.Solidworks.OffsetEdits.RestoreOffEdit import RestoreOffEdit
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# an independent distance edit must move the original cylinder before separate radius and depth changes resize it
@MarkTests.parametrize("Support", ("Front", "Top", "Right"))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestOffSizes(Support: str, Quick: bool, Geometry: bool) -> None:
    Original = ReadOffEdit(Support, Quick, Geometry)
    Before = Original.to_json()
    Distance, Radial, Length = Original.parameters
    Expected, _, _ = ReadOffsetCase(Support + "Edit", Quick)
    Target = float(Expected.parameters[0].value.value)
    Signed = -Target if Support == "Top" else Target
    Radius = float(Radial.value.value)
    Depth = float(Length.value.value)
    Moved = EditPartSizes(Original, {Distance.id: Target})
    assert Original.to_json() == Before
    First = RestoreOffEdit(Original, Moved)
    Baseline = First.to_json()
    PreviewOffEdit(First, Support, Signed, Radius, Depth)
    Wider = RestoreOffEdit(Original, EditPartSizes(First, {Radial.id: 12.625}))
    PreviewOffEdit(Wider, Support, Signed, 12.625, Depth)
    Taller = RestoreOffEdit(Original, EditPartSizes(Wider, {Length.id: 15.375}))
    PreviewOffEdit(Taller, Support, Signed, 12.625, 15.375)
    Initial = {Driver.id: float(Driver.value.value) for Driver in First.parameters[1:]}
    Reset = EditPartSizes(Taller, Initial)
    assert Reset.to_json() == First.to_json() == Baseline
