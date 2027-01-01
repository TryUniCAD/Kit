from pytest import mark as MarkTests

from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetOffsetSide import SetOffsetSide
from tests.Convert.Solidworks.OffsetEdits.PreviewOffEdit import PreviewOffEdit
from tests.Convert.Solidworks.OffsetEdits.ReadOffEdit import ReadOffEdit
from tests.Convert.Solidworks.OffsetEdits.RestoreOffEdit import RestoreOffEdit


# restoring the side after a size edit must recover the first projected design exactly even for metre inputs
@MarkTests.parametrize("Support", ("Front", "Top", "Right"))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestOffSide(Support: str, Quick: bool, Geometry: bool) -> None:
    Original = ReadOffEdit(Support + "Flip", Quick, Geometry)
    Before = Original.to_json()
    Reverse = Support == "Top"
    First = RestoreOffEdit(Original, SetOffsetSide(Original, Reverse))
    assert Original.to_json() == Before
    Baseline = First.to_json()
    Distance, Radial, Length = Original.parameters
    Amount = float(Distance.value.value)
    Radius = float(Radial.value.value)
    Depth = float(Length.value.value)
    Signed = -Amount if Reverse else Amount
    PreviewOffEdit(First, Support, Signed, Radius, Depth)
    assert SetOffsetSide(First, Reverse).to_json() == Baseline
    Opposite = RestoreOffEdit(Original, SetOffsetSide(First, not Reverse))
    PreviewOffEdit(Opposite, Support, -Signed, Radius, Depth)
    Changes = {Distance.id: 17.875, Radial.id: 7.625, Length.id: 5.125}
    Changed = RestoreOffEdit(Original, EditPartSizes(Opposite, Changes))
    Shifted = 17.875 if Reverse else -17.875
    PreviewOffEdit(Changed, Support, Shifted, 7.625, 5.125)
    Returned = RestoreOffEdit(Original, SetOffsetSide(Changed, Reverse))
    PreviewOffEdit(Returned, Support, -Shifted, 7.625, 5.125)
    Initial = {Driver.id: float(Driver.value.value) for Driver in First.parameters}
    assert EditPartSizes(Returned, Initial).to_json() == First.to_json() == Baseline
