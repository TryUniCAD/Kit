from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import TextValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Mirrors.CheckMirrData import CheckMirrData
from convert.adapters.Fusion.Native.Mirrors.CheckMirrDeps import CheckMirrDeps
from convert.adapters.Fusion.Native.Mirrors.ReadMirrParams import ReadMirrParams
from convert.adapters.Fusion.Native.Mirrors.ReadMirrPicks import (
    ReadMirrBody,
    ReadMirrPlane,
)
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Mirrors.BoundMirror import BoundMirror
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.geometry.Models.Selection import Selection, SelectPathElem
from interchange.geometry.Models.VectorSpace import SpaceVector


# checked source and defining plane become editable intent while retaining both exact result identities
def ReadMirrGraph(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Rectangle: RectSketchProof,
) -> MirrorProof:
    Pattern = ResolveField(Graph, Feature, "rPatternBaseData", "DcMirrorPatternData")
    Source = ResolveField(Graph, Feature, "rPatternSource", "DcPatternSource")
    Count = ResolveField(Graph, Pattern, "rCountUParam", "DcIntParameter")
    Stitch = ResolveField(Graph, Pattern, "mirrorStitchTolerance", "DcDoubleParameter")
    CheckMirrData(Graph, Feature, Pattern, Count, Stitch)
    Target, Backend, RecipeName = ReadMirrBody(Graph, Context, Feature, Pattern)
    PlaneRef, PlaneBack, Plane = ReadMirrPlane(Graph, Feature, Pattern)
    (Anchor,) = LinkedNodes(Graph, Feature, "dcBodies")
    if Anchor.ClassName != "DcBody":
        raise ValueError("Mirror requires one reflected body anchor")
    Result = ResolveField(Graph, Anchor, "rBody", "Body")
    SameNodes((Context.BodyNode, Result), Graph.ByClass("Body"))
    SameNodes((Context.DcBody, Anchor), Graph.ByClass("DcBody"))
    RequireFields(
        Anchor,
        {
            "rOwnFeature": LocalRef(Feature.ObjectId),
            "bodyUuid": Result.Fields["persistentId"],
            "isEliminated": False,
            "isVisibleBeforeRollback": True,
            "rParent": LocalRef(Context.Fragment.ObjectId),
        },
    )
    if (
        Anchor == Context.DcBody
        or Result.Fields["persistentId"] == Context.BodyNode.Fields["persistentId"]
    ):
        raise ValueError("Mirror result aliases its original body")
    Params = ReadMirrParams(Graph, Context, Feature, Rectangle, Count, Stitch)
    CheckMirrDeps(
        Graph,
        Context,
        Feature,
        Source,
        Count,
        Stitch,
        Target,
        Backend,
        PlaneBack,
        PlaneRef,
        Rectangle.Bindings,
    )
    CountId = ResolveField(Graph, Count, "parameter", "Parameter").Identity
    StitchId = ResolveField(Graph, Stitch, "parameter", "Parameter").Identity
    Picks = (
        Selection(
            Feature.Identity + ":source",
            TextValue(Context.BodyNode.Fields["userName"]),
            (SelectPathElem("body", Context.BodyNode.Identity),),
            query={
                "kind": "historical_body",
                "source_feature_id": Context.Extrude.Identity,
                "native_anchor_id": Context.DcBody.ObjectId,
            },
        ),
        Selection(
            Feature.Identity + ":plane",
            "YZ",
            (),
            query={
                "kind": "origin_plane",
                "native_plane_id": Plane.ObjectId,
                "normal": (1.0, 0.0, 0.0),
            },
            point=SpaceVector(0.0, 0.0, 0.0),
        ),
    )
    Definition = BoundMirror(
        Picks[0].id,
        Picks[1].id,
        Context.BodyNode.Identity,
        Result.Identity,
        CountId,
        StitchId,
    )
    StepValue = FeatureStep(
        Feature.Identity,
        TextValue(Feature.Fields["featureUserName"]),
        FeatureKind.KMirror,
        2,
        input_feature_ids=(Context.Extrude.Identity,),
        parameter_ids=(CountId, StitchId),
        definition=Definition,
        selection_ids=tuple(Value.id for Value in Picks),
        OutputBodyIds=(Context.BodyNode.Identity, Result.Identity),
    )
    return MirrorProof(
        StepValue,
        Params,
        Picks,
        Pattern,
        Source,
        Target,
        Backend,
        PlaneRef,
        PlaneBack,
        Plane,
        Count,
        Stitch,
        Result,
        Anchor,
        RecipeName,
    )
