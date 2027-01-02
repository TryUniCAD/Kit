from dataclasses import replace as ReplaceValue
from math import nextafter as NextFloat, pi as HalfTurn

from pytest import mark as TestMark, raises as RaisesError

from convert.api.HingePlane import HingePlane
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.HingePlane.OpenHinge import OpenHinge
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import MakeAxisDoc


# reversed supports and stale endpoints can still define a valid neutral intersection on the same infinite line
@TestMark.parametrize("IncludeBrep", (False, True))
def TestHingeOrder(IncludeBrep: bool) -> None:
    Source = OpenHinge(12.25, IncludeBrep)
    First, Second, Hinge = Source.feature_timeline
    Upper, Right = Source.selections
    Segment = Hinge.definition
    assert isinstance(Segment, PlaneAxis)
    Crossed = PlaneAxis(Right.id, Upper.id, Segment.EndMm, Segment.StartMm)
    Backward = ReplaceValue(
        Hinge, definition=Crossed, selection_ids=(Right.id, Upper.id)
    )
    Swapped = ReplaceValue(
        Source, selections=(Right, Upper), feature_timeline=(First, Second, Backward)
    )
    Shorter = ReplaceValue(Segment, EndMm=SpaceVector(0.0, 0.0, -0.25))
    Moved = ReplaceValue(Segment.StartMm, z=NextFloat(Segment.StartMm.z, 0.0))
    Stale = ReplaceValue(Segment, StartMm=Moved)
    for Invalid in (
        Swapped,
        ReplaceValue(
            Source,
            feature_timeline=(First, Second, ReplaceValue(Hinge, definition=Shorter)),
        ),
        ReplaceValue(
            Source,
            feature_timeline=(First, Second, ReplaceValue(Hinge, definition=Stale)),
        ),
    ):
        assert Invalid.validate() == ()
        with RaisesError(ValueError):
            _ = HingePlane(Invalid, HalfTurn / 4.0)


# an apparently correct axis still requires a complete unchanged source and matching solved geometry
def TestHingeSource() -> None:
    Source = OpenHinge(8.625, True)
    Shape = Source.brep
    assert Shape is not None
    First, *Others = Shape.faces
    Flipped = ReplaceValue(First, same_sense=not First.same_sense)
    Stale = ReplaceValue(Shape, faces=(Flipped, *Others))
    Unretained = dict(Source.metadata)
    _ = Unretained.pop("solidworks_source_bytes")
    Other = OpenHinge(20.375, False)
    Replaced = {
        **Source.metadata,
        "solidworks_source_bytes": Other.metadata["solidworks_source_bytes"],
    }
    (Result,) = Source.bodies
    Changed = ReplaceValue(Result, topology=ReplaceValue(Result.topology, volume=1.0))
    for Invalid in (
        MakeAxisDoc("HingePlane"),
        ReplaceValue(Source, metadata=Unretained),
        ReplaceValue(Source, metadata=Replaced),
        ReplaceValue(Source, source=ReplaceValue(Source.source, sha256="0" * 64)),
        ReplaceValue(Source, brep=Stale),
        ReplaceValue(Source, bodies=(Changed,)),
    ):
        with RaisesError(ValueError):
            _ = HingePlane(Invalid, HalfTurn / 4.0)


# a numeric boolean would otherwise pass the acute angle check and silently construct a one radian datum
def TestHingeLimits() -> None:
    Source = OpenHinge(12.25, False)
    for Invalid in (
        True,
        False,
        0.0,
        -0.25,
        HalfTurn / 2.0,
        HalfTurn,
        float("nan"),
        float("inf"),
        float("-inf"),
    ):
        with RaisesError(ValueError):
            _ = HingePlane(Source, Invalid)
