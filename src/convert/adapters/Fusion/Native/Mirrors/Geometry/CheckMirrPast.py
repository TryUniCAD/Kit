from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrAttrs import (
    CheckMirrAttrs,
)
from convert.adapters.Fusion.Native.Mirrors.Geometry.ReadMirrSlots import ReadMirrSlots
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    ReadFeatureTags,
    CheckFaceTags,
    SelectedCurves,
)
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedOwners import ReadProgenitors
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag


# all retained historical states must belong to the empty source predecessor or the checked extrusion and mirror results
def CheckMirrPast(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Proof: MirrorProof,
    Shape: RectGeometry,
    History: JournalModel,
) -> None:
    Initial = IntegerValue(Context.Extrude.Fields["startModelHS"])
    Source = IntegerValue(Feature.Fields["startModelHS"])
    EndState = IntegerValue(Feature.Fields["endModelHS"])
    if {Value.StateId for Value in History.States} != {
        Initial,
        Source,
        EndState,
        History.Stream.CurrentStateId,
    } or History.States[History.Stream.InitialNode].StateId != Initial:
        raise ValueError(
            "Mirror history contains additional unqualified retained states"
        )
    Empty = MakeLiveTable(History, Initial)
    if Empty.LiveSlots != (0,):
        raise ValueError("Mirror source extrusion does not begin with empty geometry")
    Table = MakeLiveTable(History, Source)
    RoleSlots = ReadMirrSlots(Table, 1)
    if set(RoleSlots) | {0} != set(Table.LiveSlots):
        raise ValueError("Mirror source predecessor contains unowned geometry")
    CheckMirrAttrs(Table)
    TagMap = ReadFeatureTags(Table)
    Shell = ReadPlacedBody(Table, 1)
    if TagMap.pop(1, None) != FeatureTag(Proof.RecipeName, (), 7, 0):
        raise ValueError("Mirror predecessor selects another source operation")
    _, _, Sides = ReadProgenitors(Graph, Context, Shape)
    _ = CheckFaceTags(
        Shell,
        TagMap,
        int(Proof.RecipeName),
        NumberValue(Context.Along.Fields["value"]),
        Sides,
        SelectedCurves(Shape),
    )
