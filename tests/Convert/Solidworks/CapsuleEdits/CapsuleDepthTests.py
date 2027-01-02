from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn

from pytest import approx as Approx, mark as MarkTests

from convert import open_document as OpenDocument
from convert.api.EditPartSizes import EditPartSizes
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.CapsuleEdits.PreviewCapEdit import PreviewCapEdit
from tests.Convert.Solidworks.CapsuleEdits.ReadCapEdit import ReadCapEdit
from tests.Convert.Solidworks.CapsuleReading.ReadShortCap import ReadShortCap
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import (
    CapsuleEdges,
    MakeCapsuleDoc,
)
from tests.Convert.Solidworks.OffsetEdits.RestoreOffEdit import RestoreOffEdit
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadPreview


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


# a change in display units must preserve the recovered short axis through a depth edit and its exact undo
@MarkTests.parametrize("Angle", (1e-12, 3.5e-14))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestShortDepth(Angle: float, Quick: bool, Geometry: bool) -> None:
    Original = ReadShortCap(Angle, Quick, Geometry)
    (Driver,) = Original.parameters
    Initial = float(Driver.value.value)
    Baseline = EditPartSizes(Original, {Driver.id: Initial})
    Target = 19.625
    Edited = RestoreOffEdit(Original, EditPartSizes(Original, {Driver.id: Target}))
    Preview = ReadPreview(Edited)
    (Solid,) = Preview.Bodies
    AreaValue = HalfTurn * 20.0**2 + 2.0 * 20.0 * 0.1
    assert Solid.topology.volume == Approx(AreaValue * Target, rel=1e-13)
    Reset = RestoreOffEdit(Original, EditPartSizes(Edited, {Driver.id: Initial}))
    assert Reset.to_json() == Baseline.to_json()
    assert ReadPreview(Reset).Bodies == ReadPreview(Baseline).Bodies


# the short segment survives at native precision but loses a step when the displayed right endpoint returns to metres
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestCapScale(Quick: bool, Geometry: bool) -> None:
    Source = MakeCapsuleDoc("Front")
    Straight = 2.0**-25
    Right = 0.512 + 2.0**-47
    Center = PlaneVector(Right - Straight / 2, 0.0)
    Edges = CapsuleEdges(Center, 0.02, Straight, 0.0)
    Profile = ReplaceValue(Source.sketches[0], entities=Edges)
    Payload, _ = PrepareProfile(ReplaceValue(Source, sketches=(Profile,)), Quick)
    Original = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Right / 0.001) * 0.001 < Right
    (Driver,) = Original.parameters
    Initial = float(Driver.value.value)
    Baseline = EditPartSizes(Original, {Driver.id: Initial})
    Target = 19.625
    Edited = RestoreOffEdit(Original, EditPartSizes(Original, {Driver.id: Target}))
    assert Edited.sketches == Baseline.sketches
    (Solid,) = ReadPreview(Edited).Bodies
    AreaValue = HalfTurn * 20.0**2 + 40.0 * Straight * 1000.0
    assert Solid.topology.volume == Approx(AreaValue * Target, rel=1e-13)
    Reset = RestoreOffEdit(Original, EditPartSizes(Edited, {Driver.id: Initial}))
    assert Reset.to_json() == Baseline.to_json()
    assert ReadPreview(Reset).Bodies == ReadPreview(Baseline).Bodies
