from dataclasses import dataclass as MakeDataClass

from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
    SameNumbers,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    MappingItems,
    NumberValue,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames
from convert.adapters.Fusion.Native.Parameters.ReadParameters import ProjectParam
from convert.adapters.Fusion.Native.Policy.CheckGraph import CheckBase
from convert.adapters.Fusion.Native.Policy.CheckExtrusion import CheckExtrusion
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.adapters.Fusion.Native.Policy.CheckScopes import CheckScopes
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Rectangle.ReadRectEdges import ReadRectEdges
from convert.adapters.Fusion.Native.Rectangle.CheckRegion import CheckRegion
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.DocumentCodec.Records.NativeAuxiliary import (
    KAuxiliarySchemas,
)
from convert.Formats.Fusion.MetaIndex import SegmentKind
from convert.Formats.Fusion.EntityCodec.Model.MatrixValue import MatrixValue
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.BodyRecipe import BodyRecipe
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeValue import RecipeValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from convert.Formats.Fusion.Moves.MoveControls import ReadMoveNodes
from convert.Formats.Fusion.Moves.MoveRecords import ReadMoveRecords
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.Move.FeatureBoundMove import BoundMove
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Move.MoveValues import GetMoveValues
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter


# checked move controls retain their portable live dependencies and exact selected source before geometry qualification
@MakeDataClass(frozen=True, slots=True)
class MoveGraphProof:
    Parameters: tuple[Parameter, ...]
    Feature: FeatureStep
    Selection: Selection
    Shift: SpaceVector
    RecipeName: str


# every semantic schema remains at its exact documented version with no opaque groups or uninterpreted stream tails
def CheckMoveSchema(Model: DocumentModel) -> None:
    Schemas = {Value.Value.ClassGuid.upper(): Value for Value in ReadNames()}
    Auxiliary = {Value.ClassGuid.upper(): Value for Value in KAuxiliarySchemas}
    for Segment in Model.Segments:
        if Segment.BulkSlack:
            raise ValueError(
                "Native Move strict projection retains unqualified bulk stream slack"
            )
        if any(
            Group.Opaque is not None
            for Record in Segment.Records
            for Group in Record.Groups
        ):
            raise ValueError("Native Move retains unqualified opaque semantic members")
        for Entry in Segment.Metadata.Classes:
            Schema = Schemas.get(Entry.ClassGuid.upper())
            if Schema is None:
                Extra = Auxiliary.get(Entry.ClassGuid.upper())
                if (
                    Segment.Metadata.Header.Segment is not SegmentKind.KBrowser
                    or Extra is None
                    or Entry.ClassSpace != "Fusion"
                    or Entry.SchemaVersion != Extra.SchemaVersion
                    or Entry.BaseGuid.upper() != Extra.BaseGuid.upper()
                ):
                    raise ValueError(
                        "Native Move auxiliary schema is not the documented empty browser class"
                    )
                continue
            if (
                Entry.SchemaVersion != Schema.Value.SchemaVersion
                or Entry.ClassSpace != Schema.ClassSpace
                or Entry.BaseGuid.upper() != Schema.Value.BaseGuid.upper()
            ):
                raise ValueError(
                    "Native Move schema is outside its exact documented version"
                )


# complete move graph admission follows per entity meaning checks before the unchanged trusted class policy
def ReadMoveGraph(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    MoveValue: NativeNode,
    Rectangle: RectSketchProof,
    AttributeNodes: tuple[NativeNode, ...],
) -> MoveGraphProof:
    CheckMoveSchema(Model)
    _ = ReadMoveNodes(ReadMoveRecords(Model), MoveValue.ObjectId)
    Matrix = ResolveField(Graph, MoveValue, "dcMoveMatrix", "DcMoveMatrix")
    SameNodes((Matrix,), Graph.ByClass("DcMoveMatrix"))
    Target, Backend, RecipeName = ReadMoveTarget(Graph, Context, MoveValue)
    CheckMoveNode(Graph, Matrix, MoveValue)
    CheckMoveNode(Graph, Backend, MoveValue)
    Bindings = tuple(
        ResolveField(Graph, Matrix, "translate" + AxisName, "DcDoubleParameter")
        for AxisName in ("X", "Y", "Z")
    )
    Parameters = ReadMoveParams(Graph, Context, MoveValue, Rectangle, Bindings)
    CheckMoveDeps(
        Graph, Context, MoveValue, Matrix, Target, Backend, Rectangle.Bindings, Bindings
    )
    CheckRegion(
        Graph,
        Context,
        tuple(Value for Value in Graph.ByClass("Line3D")),
        Model.Asset.AssetId,
        Scoped=True,
    )
    ExtraNodes = (
        MoveValue,
        Matrix,
        Backend,
        ResolveField(Graph, Backend, "rRecipe", "ASMRecipe"),
        *AttributeNodes,
    )
    Additional = tuple(dict.fromkeys(Value.ClassName for Value in ExtraNodes))
    CheckBase(Graph, Context, Rectangle=Rectangle, Additional=Additional)
    CheckFeature(Graph, Context.Extrude)
    CheckFeature(Graph, MoveValue)
    CheckExtrusion(Graph, Context)
    CheckScopes(Graph, Context, Model.Asset.AssetId)
    SelectionValue = Selection(
        f"{MoveValue.Identity}:input-body",
        TextValue(Context.BodyNode.Fields["userName"]),
        (),
        query={
            "kind": "historical_body",
            "role": "input",
            "source_feature_id": Context.Extrude.Identity,
            "native_body_id": Context.BodyNode.ObjectId,
            "native_anchor_id": Context.DcBody.ObjectId,
        },
    )
    AxisIds = tuple(
        ResolveField(Graph, Value, "parameter", "Parameter").Identity
        for Value in Bindings
    )
    Definition = BoundMove(
        (AxisIds[0], AxisIds[1], AxisIds[2]), (SelectionValue.id,), "design", False
    )
    Feature = FeatureStep(
        MoveValue.Identity,
        TextValue(MoveValue.Fields["featureUserName"]),
        FeatureKind.KMove,
        2,
        input_feature_ids=(Context.Extrude.Identity,),
        parameter_ids=AxisIds,
        definition=Definition,
        selection_ids=(SelectionValue.id,),
    )
    Shift = GetMoveValues(
        Feature,
        Definition,
        {Value.id: Value for Value in Parameters},
        {SelectionValue.id: SelectionValue},
    )
    Cached = Matrix.Fields["moveTransform"]
    if not isinstance(Cached, MatrixValue) or Cached.Entries is None:
        raise ValueError("Native Move requires an explicit cached translation")
    SameNumbers(
        Cached.Entries,
        (
            1.0,
            0.0,
            0.0,
            Shift.x / 10,
            0.0,
            1.0,
            0.0,
            Shift.y / 10,
            0.0,
            0.0,
            1.0,
            Shift.z / 10,
            0.0,
            0.0,
            0.0,
            1.0,
        ),
    )
    return MoveGraphProof(Parameters, Feature, SelectionValue, Shift, RecipeName)


# the whole body target must name the preceding extrusion body and one typed source recipe
def ReadMoveTarget(
    Graph: NativeGraph, Context: ExtrudeContext, MoveValue: NativeNode
) -> tuple[NativeNode, NativeNode, str]:
    Targets = LinkedNodes(Graph, MoveValue, "targetDataRefs")
    if len(Targets) != 1 or Targets[0].ClassName != "ModelDataRef":
        raise ValueError("Native Move requires one whole body target")
    Target = Targets[0]
    RequireFields(
        Target,
        {
            "rParentFeature": LocalRef(MoveValue.ObjectId),
            "rOwnerOccurrence": None,
            "rTargetOccurrence": None,
            "trackingType": 4,
            "xRefAssetHash": 0,
        },
    )
    Backends = LinkedNodes(Graph, Target, "dataRefs")
    if len(Backends) != 1 or Backends[0].ClassName != "DRBody":
        raise ValueError("Native Move body target has an incompatible backend")
    Backend = Backends[0]
    SameNodes((Backend,), Graph.ByClass("DRBody"))
    RequireFields(
        Backend,
        {
            "rParentFeature": LocalRef(MoveValue.ObjectId),
            "trackingType": 8,
            "updateFlag": 0,
            "xRefAssetHash": 0,
        },
    )
    SameNodes(LinkedNodes(Graph, Backend, "caches"), ())
    SameNodes(LinkedNodes(Graph, Backend, "refBodies"), (Context.DcBody,))
    if (
        ResolveField(Graph, Context.DcBody, "rBody", "Body") != Context.BodyNode
        or Graph.Resolve(Context.DcBody.Fields["rOwnFeature"]) != Context.Extrude
        or Context.DcBody.Fields["bodyUuid"] != Context.BodyNode.Fields["persistentId"]
    ):
        raise ValueError(
            "Native Move does not select its preceding exact body identity"
        )
    return Target, Backend, ReadMoveRecipe(Graph, Context, Backend)


# a whole body recipe must retain its exact typed name and component naming domain
def ReadMoveRecipe(
    Graph: NativeGraph, Context: ExtrudeContext, Backend: NativeNode
) -> str:
    Recipe = ResolveField(Graph, Backend, "rRecipe", "ASMRecipe")
    SameNodes((Recipe,), Graph.ByClass("ASMRecipe"))
    Value = Recipe.Fields["m_Recipe"]
    if not isinstance(Value, OptionalValue) or not isinstance(Value.Value, RecipeValue):
        raise ValueError("Native Move body recipe is not fully typed")
    Typed = Value.Value
    if (
        Typed.Version != 3
        or len(Typed.Tags) != 1
        or len(Typed.Tags[0]) != 1
        or Typed.LwdTags
        or not isinstance(Typed.Payload, BodyRecipe)
        or (Typed.Payload.PrimaryTagIndex, Typed.Payload.LwdTagIndex) != (0, -1)
    ):
        raise ValueError("Native Move body recipe grammar is unsupported")
    TagValue = Typed.Tags[0][0]
    NameValue = bytes(TagValue.PrimaryId).decode("ascii")
    if (
        not NameValue.isdecimal()
        or str(int(NameValue)) != NameValue
        or TagValue.SecondaryId != 7
        or TagValue.OperationIds
        or TagValue.ApproachId != 0
    ):
        raise ValueError("Native Move body recipe is not one physical whole body name")
    Component = Graph.OneClass("DcComponent")
    RequireFields(Component, {"rFusionComponent": LocalRef(Context.Component.ObjectId)})
    Entries = MappingItems(Backend.Fields["operIdTypeMap"])
    if len(Entries) != 1 or (Entries[0].First, Entries[0].Second) != (
        int(NameValue),
        Component.ObjectId,
    ):
        raise ValueError("Native Move body name map identifies another component scope")
    return NameValue


# the complete parameter table must preserve reciprocal owners live formulas and exact binding allocation
def ReadMoveParams(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    MoveValue: NativeNode,
    Rectangle: RectSketchProof,
    Bindings: tuple[NativeNode, ...],
) -> tuple[Parameter, ...]:
    Table = ResolveField(Graph, Context.Component, "rParameterTable", "ParameterTable")
    Params = LinkedNodes(Graph, Table, "children")
    SameNodes(Params, Graph.ByClass("Parameter"))
    Catalog = {TextValue(Value.Fields["userName"]): Value for Value in Params}
    if len(Catalog) != len(Params) or "" in Catalog:
        raise ValueError("Native Move parameter names are empty or repeated")
    AllBindings = (*Rectangle.Bindings, Context.Along, Context.Taper, *Bindings)
    SameNodes(AllBindings, Graph.ByClass("DcDoubleParameter"))
    Owners = (Context.SketchFeature,) * 2 + (Context.Extrude,) * 2 + (MoveValue,) * 3
    NativeOwners: dict[str, NativeNode] = {}
    for Binding, Owner in zip(AllBindings, Owners, strict=True):
        Param = ResolveField(Graph, Binding, "parameter", "Parameter")
        RequireFields(
            Binding,
            {
                "rrOwnerFeature": LocalRef(Owner.ObjectId),
                "rParentFeature": LocalRef(Owner.ObjectId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
            },
        )
        RequireFields(
            Param,
            {
                "dcParameter": LocalRef(Binding.ObjectId),
                "rParent": LocalRef(Table.ObjectId),
            },
        )
        SameNumbers(
            (NumberValue(Param.Fields["value"]),),
            (NumberValue(Binding.Fields["value"]),),
        )
        NativeOwners[Param.Identity] = Owner
    Indices = tuple(IntegerValue(Value.Fields["rparamId"]) for Value in AllBindings)
    if (
        len(set(Indices)) != len(Indices)
        or min(Indices) <= 0
        or max(Indices) != IntegerValue(Context.Fragment.Fields["nextParamId"])
    ):
        raise ValueError("Native Move binding allocation is incomplete")
    if (
        NumberValue(Context.Along.Fields["value"]) <= 0
        or NumberValue(Context.Taper.Fields["value"]) != 0
    ):
        raise ValueError("Native Move source extrusion is not positive and untapered")
    Parameters = tuple(
        ProjectParam(Value, Catalog, NativeOwners.get(Value.Identity))
        for Value in Params
    )
    return Parameters


# source and move execution order must exhaust their actual typed reciprocal dependency graph
def CheckMoveDeps(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    MoveValue: NativeNode,
    Matrix: NativeNode,
    Target: NativeNode,
    Backend: NativeNode,
    SketchBindings: tuple[NativeNode, ...],
    AxisBindings: tuple[NativeNode, ...],
) -> None:
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Plane,) = LinkedNodes(Graph, Place, "dataRefs")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    (Region,) = LinkedNodes(Graph, Profile, "dataRefs")
    ToolValue = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    Component = Graph.OneClass("DcComponent")
    Order = (
        Component,
        Plane,
        Place,
        *SketchBindings,
        Context.SketchFeature,
        Region,
        Profile,
        Context.Along,
        Context.Taper,
        ToolValue,
        Context.Extrude,
        Backend,
        Target,
        *AxisBindings,
        Matrix,
        MoveValue,
    )
    Edges = {
        (Component.ObjectId, Value.ObjectId, 4096)
        for Value in (Context.SketchFeature, Context.Extrude, MoveValue)
    }
    Edges.update(
        (First.ObjectId, Second.ObjectId, 1)
        for First, Second in (
            (Plane, Place),
            (Place, Context.SketchFeature),
            *((Value, Context.SketchFeature) for Value in SketchBindings),
            (Region, Profile),
            (Profile, ToolValue),
            (Context.Along, ToolValue),
            (Context.Taper, ToolValue),
            (ToolValue, Context.Extrude),
            (Context.Extrude, Backend),
            (Backend, Target),
            (Target, MoveValue),
            *((Value, Matrix) for Value in AxisBindings),
            (Matrix, MoveValue),
        )
    )
    Edges.update(
        (
            (Context.SketchFeature.ObjectId, Region.ObjectId, 4),
            (Context.Extrude.ObjectId, MoveValue.ObjectId, 1024),
        )
    )
    SameNodes(
        LinkedNodes(Graph, Context.SketchFeature, "childNodes"),
        (Plane, Place, *SketchBindings),
    )
    SameNodes(
        LinkedNodes(Graph, Context.Extrude, "childNodes"),
        (Region, Profile, Context.Along, Context.Taper, ToolValue),
    )
    SameNodes(
        LinkedNodes(Graph, MoveValue, "childNodes"),
        (Target, Backend, Matrix, *AxisBindings),
    )
    SameNodes(Graph.ByClass("ModelDataRef"), (Profile, Target))
    SameNodes(Graph.ByClass("SketchRegionRef"), (Region,))
    Compute = ResolveField(
        Graph, Context.Fragment, "rComputeManager", "DcComputeManager"
    )
    Dependency = ResolveField(
        Graph, Context.Fragment, "rDependencyManager", "DcDependencyManager"
    )
    RequireFields(Compute, {"sortIsCurrent": True})
    RequireFields(Dependency, {"mapsAreCurrent": True})
    if (
        LinkedNodes(Graph, Compute, "sortedNodesAll") != Order
        or ReadRectEdges(Graph, Dependency.Fields["successorMap"]) != Edges
        or ReadRectEdges(Graph, Dependency.Fields["predecessorMap"])
        != {(Second, First, KindValue) for First, Second, KindValue in Edges}
    ):
        raise ValueError(
            "Native Move compute order or reciprocal dependency graph is incomplete"
        )


# active move auxiliary nodes must retain healthy statuses and reciprocal feature ownership
def CheckMoveNode(
    Graph: NativeGraph, NodeValue: NativeNode, MoveValue: NativeNode
) -> None:
    RequireFields(
        NodeValue,
        {
            "isActive": True,
            "isEdited": False,
            "isEliminated": False,
            "rGroupRepresentative": None,
            "rParentFeature": LocalRef(MoveValue.ObjectId),
        },
    )
    Status = ResolveField(Graph, NodeValue, "status", "DcStatus")
    RequireFields(Status, {"statusType": 0})
    SameNodes(LinkedNodes(Graph, Status, "statusCodes"), ())
    Update = ResolveField(Graph, NodeValue, "rDynamicUpdateData", "DynamicUpdateData")
    RequireFields(Update, {"rOwnerNode": LocalRef(NodeValue.ObjectId)})
