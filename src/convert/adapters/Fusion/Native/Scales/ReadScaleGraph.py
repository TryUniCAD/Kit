from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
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
from convert.adapters.Fusion.Native.Policy.CheckAssembly import CheckAssembly
from convert.adapters.Fusion.Native.Policy.CheckClasses import CheckClasses
from convert.adapters.Fusion.Native.Policy.CheckContainers import CheckContainers
from convert.adapters.Fusion.Native.Policy.CheckExtrusion import CheckExtrusion
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.adapters.Fusion.Native.Policy.CheckPlacement import CheckPlacement
from convert.adapters.Fusion.Native.Policy.CheckScopes import CheckScopes
from convert.adapters.Fusion.Native.Rectangle.CheckRegion import CheckRegion
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Scales.CheckScaleDeps import CheckScaleDeps
from convert.adapters.Fusion.Native.Scales.CheckScaleNodes import CheckScaleNodes
from convert.adapters.Fusion.Native.Scales.CheckScaleSchema import CheckScaleTypes
from convert.adapters.Fusion.Native.Scales.ReadScaleCenter import ReadScaleCenter
from convert.adapters.Fusion.Native.Scales.ReadScaleParams import ReadScaleParams
from convert.adapters.Fusion.Native.Scales.ReadScaleTarget import ReadScaleTarget
from convert.adapters.Fusion.Native.Scales.ScaleGraphProof import ScaleGraphProof
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureBoundScale import BoundScale
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.BoundScaleValues import GetScaleValues
from interchange.geometry.Models.Selection import Selection


# strict scale projection requires fully closed live controls selected owners and source history before any geometry is accepted
def ReadScaleGraph(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    ScaleValue: NativeNode,
    Rectangle: RectSketchProof,
    AttributeNodes: tuple[NativeNode, ...],
) -> ScaleGraphProof:
    CheckScaleTypes(Model)
    RequireFields(
        ScaleValue,
        {
            "uniformScaling": True,
            "scaled": True,
            "xScaleFactor": None,
            "yScaleFactor": None,
            "zScaleFactor": None,
            "associationId": "00000000-0000-0000-0000-000000000000",
            "bLockedForTimelineReorder": False,
            "bLockedForTimelineRoll": False,
        },
    )
    EmptyFields(ScaleValue, ("sketchTrackingRef",))
    Factor = ResolveField(Graph, ScaleValue, "scaleFactor", "DcDoubleParameter")
    Target, Backend, BodyTag = ReadScaleTarget(Graph, Context, ScaleValue)
    Center, Descriptor, PointValue = ReadScaleCenter(Graph, Context, ScaleValue)
    Parameters = ReadScaleParams(Graph, Context, ScaleValue, Rectangle, Factor)
    CheckScaleNodes(
        Graph, Context, ScaleValue, Factor, Target, Backend, Descriptor, Center
    )
    CheckScaleDeps(
        Graph,
        Context,
        ScaleValue,
        Factor,
        Target,
        Backend,
        Descriptor,
        Center,
        Rectangle.Bindings,
    )
    CheckRegion(
        Graph, Context, Graph.ByClass("Line3D"), Model.Asset.AssetId, Scoped=True
    )
    ExtraNodes = (
        ScaleValue,
        Backend,
        Center,
        ResolveField(Graph, Backend, "rRecipe", "ASMRecipe"),
        *AttributeNodes,
        *Graph.ByClass("ETCachedPoint3d"),
    )
    CheckClasses(
        Graph,
        Rectangle=Rectangle,
        Additional=tuple(dict.fromkeys(Value.ClassName for Value in ExtraNodes)),
    )
    CheckAssembly(Graph, Context)
    CheckContainers(Graph, Context)
    CheckPlacement(Graph, Context, Rectangle=Rectangle, Scoped=True)
    for NodeValue in (Context.SketchFeature, Context.Extrude, ScaleValue):
        CheckFeature(Graph, NodeValue)
    CheckExtrusion(Graph, Context)
    CheckScopes(Graph, Context, Model.Asset.AssetId)
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.Component.Fields["massProperties"]).values()
    ):
        raise ValueError("Native Scale component mass overrides are unsupported")
    SelectionValue = Selection(
        f"{ScaleValue.Identity}:input-body",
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
    ParameterId = ResolveField(Graph, Factor, "parameter", "Parameter").Identity
    Definition = BoundScale((ParameterId,), PointValue.id, (SelectionValue.id,))
    Feature = FeatureStep(
        ScaleValue.Identity,
        TextValue(ScaleValue.Fields["featureUserName"]),
        FeatureKind.KScale,
        2,
        input_feature_ids=(Context.Extrude.Identity,),
        parameter_ids=(ParameterId,),
        definition=Definition,
        selection_ids=(SelectionValue.id, PointValue.id),
    )
    Factors, Point = GetScaleValues(
        Feature,
        Definition,
        {Value.id: Value for Value in Parameters},
        {Value.id: Value for Value in (SelectionValue, PointValue)},
    )
    if NumberValue(ScaleValue.Fields["cacheScaleFactor"]) != Factors.x:
        raise ValueError(
            "Native Scale cached factor differs from its driving parameter"
        )
    return ScaleGraphProof(
        Parameters, Feature, (SelectionValue, PointValue), Factors, Point, BodyTag
    )
