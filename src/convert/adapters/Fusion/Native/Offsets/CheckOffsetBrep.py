from convert.adapters.Fusion.Native.Cuts.CheckCutSolid import CheckCutSolid
from convert.adapters.Fusion.Native.Cuts.PrismRings import PrismRings
from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Offsets.OffsetProof import OffsetProof
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.Formats.Fusion.BrepCodec.Journal.EmitJournal import EmitJournal
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.VectorMath import Normalize
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import ReadAsmTable
from convert.adapters.Fusion.Native.Offsets.CheckOffsetName import CheckOffsetName
from interchange.brep.Topology.BrepModel import BrepModel


# the selected historical cap and signed distance must explain every final physical boundary and the retained exact source body identity
def CheckOffsetBrep(
    Proof: OffsetProof, Shape: RectGeometry, Geometry: BrepModel
) -> int:
    Context = Proof.Context
    Depth = NumberValue(Context.Along.Fields["value"]) * 10
    Normal = Normalize(Proof.FaceValue.Surface.Normal)
    SameNumbers(
        tuple(-Value if Proof.FaceValue.Reversed else Value for Value in Normal),
        (0.0, 0.0, 1.0),
    )
    Points = tuple(
        ReadVertexPoint(Proof.Table, Value.StartVertex)
        for Value in Proof.FaceValue.BoundaryUses
    )
    Expected = {
        (Point.x / 10, Point.y / 10, Depth / 10)
        for LineValue in Shape.Lines
        for Point in (LineValue.start, LineValue.end)
    }
    if set(Points) != Expected:
        raise ValueError(
            "Offset selected cap differs from its owned source sketch and extent"
        )
    Lower = (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0)
    Upper = (
        (Shape.BasePoint[0] + Shape.Width) / 10,
        (Shape.BasePoint[1] + Shape.Depth) / 10,
        Depth / 10,
    )
    _ = CheckCuboid(
        Proof.Table, ReadPlacedBody(Proof.Table, Proof.BodySlot), Lower, Upper
    )
    After = MakeLiveTable(
        Proof.History, IntegerValue(Proof.FeatureNode.Fields["endModelHS"])
    )
    Slots = tuple(
        Index
        for Index in After.LiveSlots
        if isinstance(After.Entities[Index], BodyNode)
    )
    if len(Slots) != 1:
        raise ValueError("Offset terminal history must retain exactly one body")
    Handle = ReadPlacedBody(Proof.Table, Proof.BodySlot).EntityTag
    Solid = ReadPlacedBody(After, Slots[0])
    if Solid.EntityTag != Handle or HoleOwnerTags(After, Slots[0]) != HoleOwnerTags(
        Proof.Table, Proof.BodySlot
    ):
        raise ValueError(
            "Offset final body identity differs from its selected predecessor"
        )
    _ = CheckCuboid(After, Solid, Lower, (*Upper[:2], (Depth + Proof.Distance) / 10))
    Rings = PrismRings(
        tuple(LineValue.start for LineValue in Shape.Lines), 0.0, Depth + Proof.Distance
    )
    CheckCutSolid(After, Slots[0], Rings)
    return CheckOffsetName(
        ReadAsmTable(EmitJournal(Proof.History)), After, Handle, Geometry, Shape
    )
