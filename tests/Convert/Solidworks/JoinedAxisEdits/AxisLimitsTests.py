from dataclasses import replace as ReplaceValue
from math import nextafter as NextFloat

from pytest import raises as RaisesError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.EditJoinedPart import (
    EditJoinedPart,
    PreviewJoined,
    ProjectJoined,
    RestoreJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from tests.Convert.Solidworks.JoinedAxis.HingeWireTests import HingeBytes
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import (
    KAxisPlate,
    KAxisSeed,
    MakeAxisDoc,
)
from tests.Convert.Solidworks.JoinedAxisRead.HingeBreakTests import BreakHinge


# the edit guards need the actual retained archive and independently recovered owner identities
def OpenAxisPart(IncludeBrep: bool, Height: float = KAxisSeed[4]) -> CadDocument:
    Model = MakeAxisDoc(
        "AxisLimits",
        Raised=(KAxisSeed[0], KAxisSeed[1], KAxisSeed[2], KAxisSeed[3], Height),
    )
    return OpenDocument(
        HingeBytes(Model), source_format=KPartFormatId, include_brep=IncludeBrep
    )


# a point on the intersection line can be valid in isolation but stale for the stock height
def TestAxisStale() -> None:
    Source = OpenAxisPart(True)
    Plate, Raised, Hinge = Source.feature_timeline
    Segment = Hinge.definition
    assert isinstance(Segment, PlaneAxis)
    Moved = ReplaceValue(Segment.EndMm, z=NextFloat(Segment.EndMm.z, 0.0))
    Shorter = ReplaceValue(Hinge, definition=ReplaceValue(Segment, EndMm=Moved))
    Damaged = ReplaceValue(Source, feature_timeline=(Plate, Raised, Shorter))
    assert Damaged.validate() == ()
    with RaisesError(ValueError):
        _ = ProjectJoined(Damaged)
    DriverId = Source.parameters[1].id
    Edited = EditJoinedPart(Source, {DriverId: 20.375})
    First, Second, Current = Edited.feature_timeline
    assert Current.definition != Segment
    Stale = ReplaceValue(Edited, feature_timeline=(First, Second, Hinge))
    assert Stale.validate() == ()
    with RaisesError(ValueError):
        _ = ProjectJoined(Stale)
    with RaisesError(ValueError):
        _ = EditJoinedPart(Stale, {DriverId: KAxisSeed[4]})


# even a consistent renumbering of the axis and its selected owners loses the original public identities
def TestAxisOwners() -> None:
    Source = OpenAxisPart(False)
    Edited = EditJoinedPart(Source, {Source.parameters[0].id: 6.0})
    Plate, Raised, Hinge = Edited.feature_timeline
    Upper, Right = Edited.selections
    Segment = Hinge.definition
    assert isinstance(Segment, PlaneAxis)
    Renamed = ReplaceValue(Upper, id="replacement:top")
    Rebound = ReplaceValue(
        Hinge,
        selection_ids=(Renamed.id, Right.id),
        definition=ReplaceValue(Segment, FirstPlaneSelectionId=Renamed.id),
    )
    Altered = ReplaceValue(Hinge, id="replacement:axis")
    for Forged in (
        ReplaceValue(
            Edited,
            selections=(Renamed, Right),
            feature_timeline=(Plate, Raised, Rebound),
        ),
        ReplaceValue(Edited, feature_timeline=(Plate, Raised, Altered)),
    ):
        assert Forged.validate() == ()
        with RaisesError(ValueError):
            _ = PreviewJoined(Forged)
    Partial = OpenDocument(
        BreakHinge("planes"), source_format=KPartFormatId, strict=False
    )
    assert any(
        Issue.code == "sldprt.joined_unresolved" for Issue in Partial.diagnostics
    )
    with RaisesError(ValueError):
        _ = ProjectJoined(Partial)


# the raised footprint still fits after either translation but the principal display requires the model origin
def TestAxisOrigin() -> None:
    Baseline = ProjectJoined(OpenAxisPart(False))
    Plate = Baseline.sketches[0]
    Hinge = Baseline.feature_timeline[-1]
    TinyShift = NextFloat(0.0, 1.0)
    for Shifted in (
        (1.0, 0.0, 121.0, 90.0),
        (0.0, -1.0, 120.0, 89.0),
        (TinyShift, 0.0, 120.0, 90.0),
        (0.0, -TinyShift, 120.0, 90.0),
    ):
        with RaisesError(ValueError):
            _ = EditJoinedPart(Baseline, Bounds={Plate.id: Shifted})
    with RaisesError(ValueError):
        _ = EditJoinedPart(Baseline, {Hinge.id: 20.375})
    with RaisesError(ValueError):
        _ = EditJoinedPart(Baseline, Bounds={Hinge.selection_ids[0]: KAxisPlate[:4]})


# a true flag compares equal to a one metre depth but cannot authenticate a dimension
def TestAxisProof() -> None:
    Source = OpenAxisPart(False, 1000.0)
    First, Second = Source.parameters
    Edited = EditJoinedPart(Source, {Second.id: 8.625})
    Plate, Raised = Source.sketches
    Depths = {First.id: First.value.value, Second.id: True}
    assert (
        Second.value.value == 1.0
        and Depths == Edited.metadata["solidworks.join_depths_m"]
    )
    Bounds = {Plate.id: KAxisPlate[:4], Raised.id: (86.0, 34.0, 98.0, 43.0)}
    for Change in (
        {"solidworks.join_depths_m": Depths},
        {
            "solidworks.join_depths_m": {
                First.id: First.value.value,
                Second.id: NextFloat(1.0, 0.0),
            }
        },
        {"solidworks.join_bounds_mm": Bounds},
    ):
        Forged = ReplaceValue(Edited, metadata={**Edited.metadata, **Change})
        with RaisesError(ValueError):
            _ = RestoreJoined(Forged)
    Changed = ReplaceValue(Edited.source, sha256="0" * 64)
    with RaisesError(ValueError):
        _ = PreviewJoined(ReplaceValue(Edited, source=Changed))
