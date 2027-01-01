from pytest import mark as MarkTests

from convert.api.EditPartSizes import EditPartSizes
from interchange.Enums.EnumUnits import UnitSystem
from tests.Convert.Solidworks.CapsuleEdits.PreviewCapEdit import PreviewCapEdit
from tests.Convert.Solidworks.CapsuleEdits.ReadCapEdit import ReadCapEdit
from tests.Convert.Solidworks.OffsetEdits.RestoreOffEdit import RestoreOffEdit


# independent increases and decreases must undo exactly after discarding all archive bytes and the original solid
@MarkTests.parametrize(("Support", "Target"), (("Front", 19.625), ("Top", 8.375)))
@MarkTests.parametrize("UnitsValue", (UnitSystem.KMeter, UnitSystem.KMillimeter))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestCapDepth(
    Support: str, Target: float, UnitsValue: UnitSystem, Quick: bool, Geometry: bool
) -> None:
    Original = ReadCapEdit(Support, UnitsValue, Quick, Geometry)
    Before = Original.to_json()
    (Driver,) = Original.parameters
    Initial = float(Driver.value.value)
    Baseline = EditPartSizes(Original, {Driver.id: Initial}).to_json()
    Edited = RestoreOffEdit(Original, EditPartSizes(Original, {Driver.id: Target}))
    assert Original.to_json() == Before
    PreviewCapEdit(Original, Edited, Support, UnitsValue, Target)
    Snapshot = Edited.to_json()
    Reset = RestoreOffEdit(Original, EditPartSizes(Edited, {Driver.id: Initial}))
    assert Edited.to_json() == Snapshot
    assert Reset.to_json() == Baseline
    PreviewCapEdit(Original, Reset, Support, UnitsValue, Initial)
