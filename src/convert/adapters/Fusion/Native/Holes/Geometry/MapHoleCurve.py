from math import sqrt as SquareRoot

from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleCurve import CheckHoleCircle
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EllipseNode import EllipseNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.StraightNode import StraightNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.CheckLineEdge import CheckLineEdge
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from interchange.brep.Curves.BrepCurves import BrepCurve, CircleCurve, LineCurve
from interchange.geometry.Models.VectorSpace import SpaceVector


# source curve scales and parameter directions must remain explicit rather than becoming sampled approximations
def MapHoleCurve(Table: LiveTable, EdgeRef: int, Identity: str) -> BrepCurve:
    EdgeValue = RequireLive(Table, EdgeRef, EdgeNode)
    CurveRef = StableRef(Table, EdgeValue.CurveRef)
    Curve = Table.Entities[CurveRef]
    Attributes = {
        "fusion.asm.curve_slot": CurveRef,
        "fusion.asm.edge_reversed": EdgeValue.Reversed,
    }
    if isinstance(Curve, StraightNode):
        CheckLineEdge(Table, EdgeRef)
        return LineCurve(
            Identity,
            SpaceVector(*(Value * 10 for Value in Curve.OriginCm)),
            SpaceVector(*(Value * 10 for Value in Curve.DirectionVector)),
            attributes=Attributes,
        )
    if not isinstance(Curve, EllipseNode):
        raise ValueError("Hole edge has an unqualified carrier type")
    Curve = CheckHoleCircle(Table, EdgeRef)
    Radius = SquareRoot(sum(Value * Value for Value in Curve.MajorAxisCm))
    return CircleCurve(
        Identity,
        SpaceVector(*(Value * 10 for Value in Curve.OriginCm)),
        SpaceVector(*Curve.Normal),
        SpaceVector(*(Value / Radius for Value in Curve.MajorAxisCm)),
        Radius * 10,
        attributes=Attributes,
    )
