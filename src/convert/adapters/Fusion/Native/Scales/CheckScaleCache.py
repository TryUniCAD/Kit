from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Rectangle.CurveTags import CurveTag
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Scales.ScaleGraphProof import ScaleGraphProof
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import ReadFeatureTags
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.Formats.Fusion.BrepCodec.Journal.EmitJournal import EmitJournal
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import ReadAsmTable
from convert.Formats.Fusion.Topology.AsmEdge.PrismCache import ReadPrismCache
from interchange.brep.Topology.BrepModel import BrepModel


# both historical selected geometry and the independently derived final prism must agree with the same exact live body handle
def CheckScaleCache(
    Context: ExtrudeContext,
    ScaleValue: NativeNode,
    Shape: RectGeometry,
    Proof: ScaleGraphProof,
    History: JournalModel,
    Handle: int,
    ResultGeometry: BrepModel,
) -> int:
    StartState = IntegerValue(ScaleValue.Fields["startModelHS"])
    EndState = IntegerValue(ScaleValue.Fields["endModelHS"])
    if (
        not 0
        <= StartState
        < EndState
        == History.Stream.CurrentStateId
        == History.Stream.MaxStateId
        or IntegerValue(Context.Extrude.Fields["endModelHS"]) != StartState
    ):
        raise ValueError(
            "Native Scale journal states do not close its predecessor history"
        )
    Before = MakeLiveTable(History, StartState)
    After = MakeLiveTable(History, EndState)
    for Table in (Before, After):
        Slots = tuple(
            Index
            for Index in Table.LiveSlots
            if isinstance(Table.Entities[Index], BodyNode)
        )
        if len(Slots) != 1:
            raise ValueError("Native Scale journal must retain one selected body")
        BodyValue = Table.Entities[Slots[0]]
        TagValue = ReadFeatureTags(Table).get(Slots[0])
        if (
            not isinstance(BodyValue, BodyNode)
            or BodyValue.Prefix.EntityTag != Handle
            or TagValue is None
            or (
                TagValue.PrimaryId.encode("ascii"),
                TagValue.OperationIds,
                TagValue.SecondaryId,
                TagValue.ApproachId,
            )
            != (
                bytes(Proof.BodyTag.PrimaryId),
                Proof.BodyTag.OperationIds,
                Proof.BodyTag.SecondaryId,
                Proof.BodyTag.ApproachId,
            )
        ):
            raise ValueError(
                "Native Scale journal body identity differs from its selected recipe"
            )
        Shell = ReadPlacedBody(Table, Slots[0])
        if Table is Before:
            _ = CheckCuboid(
                Table,
                Shell,
                (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0),
                (
                    (Shape.BasePoint[0] + Shape.Width) / 10,
                    (Shape.BasePoint[1] + Shape.Depth) / 10,
                    NumberValue(Context.Along.Fields["value"]),
                ),
            )
        else:
            SameNumbers(
                (Shell.VolumeCm3,),
                (
                    Shape.Width
                    * Shape.Depth
                    / 100
                    * NumberValue(Context.Along.Fields["value"])
                    * Proof.Factors.x
                    * Proof.Factors.y
                    * Proof.Factors.z,
                ),
            )
    return ReadPrismCache(
        ReadAsmTable(EmitJournal(History)),
        Handle,
        frozenset((Handle,)),
        ResultGeometry,
        tuple(CurveTag(Value) for Value in Shape.LineNodes),
    )
