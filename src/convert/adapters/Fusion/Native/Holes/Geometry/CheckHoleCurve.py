from math import cos as Cosine, sin as SineValue, pi as PiValue, sqrt as SquareRoot

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EllipseNode import EllipseNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef


# full circular carriers must reach their declared endpoint with exact orientation and axial parameter domains
def CheckHoleCircle(Table: LiveTable, EdgeRef: int) -> EllipseNode:
    EdgeValue = RequireLive(Table, EdgeRef, EdgeNode)
    Curve = RequireLive(Table, EdgeValue.CurveRef, EllipseNode)
    Radius = SquareRoot(sum(Value * Value for Value in Curve.MajorAxisCm))
    SameNumbers(
        (
            Curve.EllipseRatio,
            abs(Curve.Normal[2]),
            Curve.Normal[0],
            Curve.Normal[1],
            Curve.MajorAxisCm[2],
        ),
        (1, 1, 0, 0, 0),
    )
    SameNumbers((abs(EdgeValue.EndParam - EdgeValue.StartParam),), (2 * PiValue,))
    if (
        Radius <= 0
        or Curve.LowerBound is not None
        or Curve.UpperBound is not None
        or StableRef(Table, EdgeValue.StartVertex)
        != StableRef(Table, EdgeValue.EndVertex)
    ):
        raise ValueError(
            "Hole circular edge is not a complete untrimmed periodic carrier"
        )
    Major = tuple(Value / Radius for Value in Curve.MajorAxisCm)
    Minor = (-Curve.Normal[2] * Major[1], Curve.Normal[2] * Major[0], 0)
    ParamValue = -EdgeValue.StartParam if EdgeValue.Reversed else EdgeValue.StartParam
    Evaluated = tuple(
        Curve.OriginCm[Index]
        + Radius
        * (Cosine(ParamValue) * Major[Index] + SineValue(ParamValue) * Minor[Index])
        for Index in range(3)
    )
    SameNumbers(
        Evaluated, ReadVertexPoint(Table, StableRef(Table, EdgeValue.StartVertex))
    )
    return Curve
