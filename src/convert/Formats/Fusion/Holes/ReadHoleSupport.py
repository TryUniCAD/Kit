from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import CheckMoveNode
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.Holes.HoleSourceFace import HoleSourceFace
from convert.Formats.Fusion.Holes.HoleSourceOwner import HoleSourceOwner
from convert.Formats.Fusion.Holes.SelectHole import SelectHole
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# every selected point axis and body backend must retain the exact feature component scope and reference lifecycle before topology resolution
def ReadHoleSupport(
    Model: DocumentModel, Graph: NativeGraph
) -> tuple[HoleIntentProof, FaceBoundary, FeatureTag]:
    Context, Feature = SelectHole(Graph)
    CheckFeature(Graph, Feature)
    Proof = HoleSourceOwner(Model, Graph, Context, Feature)
    Parent = ResolveField(Graph, Context.Fragment, "rNodes", "DcNodes")
    Scope = {
        "assetId": Model.Asset.AssetId,
        "scopeEntityIdentifier": Context.Component.Fields["persistentId"],
        "scopeIdType": 2,
        "segmentId": 0,
    }
    for NodeValue in (
        Proof.Origin,
        Proof.AxisValue,
        Proof.Target,
        Proof.Backend,
        Proof.PointRef,
        Proof.AxisRef,
    ):
        CheckMoveNode(Graph, NodeValue, Feature)
        RequireFields(NodeValue, {"rParent": LocalRef(Parent.ObjectId)})
        if any(Group.Opaque is not None for Group in NodeValue.Groups):
            raise ValueError(
                "Hole selected reference retains unqualified opaque fields"
            )
    for NodeValue in (Proof.Backend, Proof.PointRef, Proof.AxisRef):
        SameNodes(LinkedNodes(Graph, NodeValue, "refBodies"), (Context.DcBody,))
        if ObjectFields(NodeValue.Fields["rScope"]) != Scope:
            raise ValueError(
                "Hole selected reference has another asset component or state scope"
            )
    for NodeValue in (Proof.Target, Proof.Origin, Proof.AxisValue):
        RequireFields(
            NodeValue,
            {
                "rOwnerOccurrence": None,
                "rTargetOccurrence": None,
                "updateFlag": 0,
                "xRefAssetHash": 0,
            },
        )
        EmptyFields(NodeValue, ("refBodies",))
    for NodeValue in (Proof.PointRef, Proof.AxisRef):
        RequireFields(
            NodeValue,
            {"bDirReversedAgainstRefEntity": False, "bAlwaysRecompute": False},
        )
    Boundary, BodyTag = HoleSourceFace(Graph, Proof)
    return Proof, Boundary, BodyTag
