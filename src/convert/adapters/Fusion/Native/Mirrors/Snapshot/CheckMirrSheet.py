from convert.adapters.Fusion.Native.Holes.Snapshot.CheckSheetRoot import CheckSheetRoot
from itertools import product as CrossValues

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleWalk import (
    ReadHoleLoops,
    ReadHoleUses,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.CheckLineEdge import CheckLineEdge
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive


# support and profile sheets must reproduce their distinct selected source plane and complete stock perimeter
def CheckMirrSheet(
    Table: LiveTable, RootRef: int, Shape: RectGeometry, Height: float, Sided: bool
) -> int:
    FaceRef = CheckSheetRoot(Table, RootRef)
    FaceValue = RequireLive(Table, FaceRef, FaceNode)
    Surface = RequireLive(Table, FaceValue.Surface, PlaneNode)
    if (
        FaceValue.NextFace != -1
        or FaceValue.DoubleSided is not Sided
        or FaceValue.Reversed
        or Surface.ReversedV
        or any(
            Value is not None
            for Value in (
                Surface.ULower,
                Surface.UUpper,
                Surface.VLower,
                Surface.VUpper,
            )
        )
    ):
        raise ValueError(
            "Mirror snapshot sheet has another surface orientation or domain"
        )
    SameNumbers(Surface.Normal, (0, 0, 1))
    SameNumbers((Surface.OriginCm[2] * 10,), (Height,))
    (LoopRef,) = ReadHoleLoops(Table, FaceRef)
    UseValues = tuple(
        RequireLive(Table, UseRef, CoedgeNode)
        for UseRef in ReadHoleUses(Table, LoopRef)
    )
    if len(UseValues) != 4:
        raise ValueError("Mirror snapshot sheet does not have four selected sides")
    Edges = tuple(RequireLive(Table, Value.EdgeRef, EdgeNode) for Value in UseValues)
    Points = tuple(
        ReadVertexPoint(
            Table, Value.EndVertex if UseValue.Reversed else Value.StartVertex
        )
        for UseValue, Value in zip(UseValues, Edges, strict=True)
    )
    for Value in UseValues:
        CheckLineEdge(Table, Value.EdgeRef)
    Expected = sorted(
        (*Point, Height / 10)
        for Point in CrossValues(
            (Shape.BasePoint[0] / 10, (Shape.BasePoint[0] + Shape.Width) / 10),
            (Shape.BasePoint[1] / 10, (Shape.BasePoint[1] + Shape.Depth) / 10),
        )
    )
    SameNumbers(
        tuple(Value for Point in sorted(Points) for Value in Point),
        tuple(Value for Point in Expected for Value in Point),
    )
    return FaceRef
