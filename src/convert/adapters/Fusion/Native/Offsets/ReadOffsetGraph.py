from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Offsets.CheckOffsetDeps import CheckOffsetDeps
from convert.adapters.Fusion.Native.Offsets.CheckOffsetNode import CheckOffsetNode
from convert.adapters.Fusion.Native.Offsets.OffsetProof import OffsetProof
from convert.adapters.Fusion.Native.Offsets.ReadOffsetFace import ReadOffsetFace
from convert.adapters.Fusion.Native.Offsets.ReadOffsetParam import ReadOffsetParam
from convert.adapters.Fusion.Native.Offsets.ReadOffsetTarget import (
    ReadOffsetBody,
    ReadOffsetRef,
)
from convert.adapters.Fusion.Native.Policy.CheckAssembly import CheckAssembly
from convert.adapters.Fusion.Native.Policy.CheckClasses import CheckClasses
from convert.adapters.Fusion.Native.Policy.CheckContainers import CheckContainers
from convert.adapters.Fusion.Native.Policy.CheckExtrusion import CheckExtrusion
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.adapters.Fusion.Native.Policy.CheckPlacement import CheckPlacement
from convert.adapters.Fusion.Native.Policy.CheckScopes import CheckScopes
from convert.adapters.Fusion.Native.Rectangle.CheckRegion import CheckRegion
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Offsets.CheckOffsetType import CheckOffsetType
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.Offsets.FaceOffset import FaceOffset
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection


# strict face offset admission closes live controls selected history dependencies and every supported source class before geometry projection
def ReadOffsetGraph(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Rectangle: RectSketchProof,
    AttributeNodes: tuple[NativeNode, ...],
) -> OffsetProof:
    CheckOffsetType(Model)
    RequireFields(
        Feature,
        {
            "associationId": "00000000-0000-0000-0000-000000000000",
            "bLockedForTimelineReorder": False,
            "bLockedForTimelineRoll": False,
        },
    )
    Distance = ResolveField(Graph, Feature, "rParamDistance", "DcDoubleParameter")
    Target, Backend = ReadOffsetRef(Model, Graph, Context, Feature)
    History, Table, BodySlot = ReadOffsetBody(Model, Graph, Context, Feature)
    Boundary = ReadOffsetFace(Graph, Context, Backend, Table, BodySlot)
    Parameters = ReadOffsetParam(Graph, Context, Feature, Rectangle, Distance)
    CheckOffsetNode(Graph, Context, Feature, Distance, Target, Backend)
    CheckOffsetDeps(
        Graph, Context, Feature, Distance, Target, Backend, Rectangle.Bindings
    )
    CheckRegion(
        Graph, Context, Graph.ByClass("Line3D"), Model.Asset.AssetId, Scoped=True
    )
    CheckOffsetBase(Graph, Context, Feature, Rectangle, AttributeNodes, Backend)
    Value = NumberValue(Distance.Fields["value"]) * 10
    if Value <= 0:
        raise ValueError("Offset strict profile requires a positive top face distance")
    SelectionValue = Selection(
        f"{Feature.Identity}:input-face",
        TextValue(Context.BodyNode.Fields["userName"]),
        (),
        query={
            "kind": "historical_face",
            "role": "input",
            "source_feature_id": Context.Extrude.Identity,
            "native_body_id": Context.BodyNode.ObjectId,
            "native_anchor_id": Context.DcBody.ObjectId,
            "native_face_slot": Boundary.FaceRef,
            "native_history_state": Table.StateId,
        },
    )
    ParamId = ResolveField(Graph, Distance, "parameter", "Parameter").Identity
    Definition = FaceOffset(Context.BodyNode.Identity, SelectionValue.id, ParamId)
    StepValue = FeatureStep(
        Feature.Identity,
        TextValue(Feature.Fields["featureUserName"]),
        FeatureKind.KOffset,
        2,
        input_feature_ids=(Context.Extrude.Identity,),
        parameter_ids=(ParamId,),
        definition=Definition,
        selection_ids=(SelectionValue.id,),
    )
    return OffsetProof(
        Context,
        Feature,
        Target,
        Backend,
        History,
        Table,
        BodySlot,
        Boundary,
        Parameters,
        StepValue,
        SelectionValue,
        Value,
    )


# the source profile remains fully checked without widening the shared class or placement policy
def CheckOffsetBase(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Rectangle: RectSketchProof,
    AttributeNodes: tuple[NativeNode, ...],
    Backend: NativeNode,
) -> None:
    ExtraNodes = (
        Feature,
        Backend,
        ResolveField(Graph, Backend, "rRecipe", "ASMRecipe"),
        *AttributeNodes,
    )
    CheckClasses(
        Graph,
        Rectangle=Rectangle,
        Additional=tuple(dict.fromkeys(Value.ClassName for Value in ExtraNodes)),
    )
    CheckAssembly(Graph, Context)
    CheckContainers(Graph, Context)
    CheckPlacement(Graph, Context, Rectangle=Rectangle, Scoped=True)
    for NodeValue in (Context.SketchFeature, Context.Extrude, Feature):
        CheckFeature(Graph, NodeValue)
    CheckExtrusion(Graph, Context)
    CheckScopes(
        Graph, Context, TextValue(ObjectFields(Backend.Fields["rScope"])["assetId"])
    )
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.Component.Fields["massProperties"]).values()
    ):
        raise ValueError("Offset component mass overrides are unsupported")
