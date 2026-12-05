from math import hypot as Hypot
from typing import Mapping as TypeMap

from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.Features.Thin.ThinValues import GetThinValues
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter


# geometry must derive from current bindings and the selected directed line rather than saved mass or payloads
def MakeThinBody(
    StepValue: FeatureStep,
    Definition: ThinExtrude,
    Parameters: TypeMap[str, Parameter],
    Sketches: TypeMap[str, Sketch],
    Frames: TypeMap[str, SupportPlane],
    BodyId: str,
) -> tuple[BrepModel, float, float, BoundingBox]:
    Frame, LineValue, Width, Lower, Upper = GetThinValues(
        StepValue, Definition, Parameters, Sketches, Frames
    )
    DeltaX, DeltaY = (
        LineValue.end.x - LineValue.start.x,
        LineValue.end.y - LineValue.start.y,
    )
    Length = Hypot(DeltaX, DeltaY)
    Normal = (-DeltaY / Length, DeltaX / Length)
    Sides = (
        (0.0, Width)
        if Definition.WallMode == 1
        else (-Width, 0.0) if Definition.WallMode == 0 else (-Width / 2, Width / 2)
    )
    Points = tuple(
        PlaneVector(Point.x + Normal[0] * SideValue, Point.y + Normal[1] * SideValue)
        for Point, SideValue in (
            (LineValue.start, Sides[0]),
            (LineValue.end, Sides[0]),
            (LineValue.end, Sides[1]),
            (LineValue.start, Sides[1]),
        )
    )
    RingValue = tuple(
        LineGeometry(Points[Index], Points[(Index + 1) % 4]) for Index in range(4)
    )
    Geometry, Volume, AreaValue, Bounds = BuildPrism(
        BodyId, Frame, RingValue, Lower, Upper
    )
    if Geometry.validate(frozenset({BodyId})):
        raise ValueError("thin generated prism is invalid")
    return Geometry, Volume, AreaValue, Bounds
