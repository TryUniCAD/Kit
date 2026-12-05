from collections.abc import Mapping
from convert.Formats.Fusion.Moves.MoveRecords import (
    MoveRecord,
    RequireFields,
    ResolveField,
    LinkedNodes,
    ObjectFields,
)
from convert.Formats.Fusion.BodyInputs.InputContext import InputContext
from convert.Formats.Fusion.Extrudes.ExtrudeResult import CheckExtAnchor
from convert.Formats.Fusion.Extrudes.SolidCreators import IsSavedActive
from convert.Formats.Fusion.ParamProjection import ParamOrigin
from convert.Formats.Fusion.Topology.BodyAnchor import ReadBodyAnchor
from convert.Formats.Fusion.Topology.BodyIdentity import CheckBodyGuid
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection


# the selected historical body must remain in the same asset component and preceding creator scope
def ReadMoveSource(
    Graph: Mapping[int, MoveRecord],
    Context: InputContext,
    BulkData: bytes,
    Receiver: FeatureStep,
    Feature: MoveRecord,
    AssetId: str,
) -> tuple[Selection, FeatureStep]:
    Targets = LinkedNodes(Graph, Feature, "targetDataRefs")
    if len(Targets) != 1 or Targets[0].ClassName != "ModelDataRef":
        raise ValueError("Fusion Move needs one typed whole body target")
    Proxy = Targets[0]
    RequireFields(
        Proxy,
        {
            "rOwnerOccurrence": None,
            "rTargetOccurrence": None,
            "trackingType": 4,
            "rParentFeature": LocalRef(Feature.ObjectId),
            "xRefAssetHash": 0,
        },
    )
    Backends = LinkedNodes(Graph, Proxy, "dataRefs")
    if len(Backends) != 1 or Backends[0].ClassName != "DRBody":
        raise ValueError("Fusion Move target is not one body reference")
    Backend = Backends[0]
    RequireFields(
        Backend,
        {
            "rParentFeature": LocalRef(Feature.ObjectId),
            "trackingType": 8,
            "xRefAssetHash": 0,
        },
    )
    CheckMoveScope(Graph, Context, Backend, AssetId)
    Anchors = LinkedNodes(Graph, Backend, "refBodies")
    if len(Anchors) != 1 or Anchors[0].ClassName != "DcBody":
        raise ValueError("Fusion Move target has an ambiguous body anchor")
    Anchor = Anchors[0]
    BodyValue = ResolveField(Graph, Anchor, "rBody", "Body")
    BodyId, SourceId = ReadBodyAnchor(BulkData, Context.Owners, Anchor.ObjectId)
    Source = Context.Steps.get(SourceId)
    Scope = Context.Scopes.get(Feature.ObjectId)
    if (
        Source is None
        or Source.order >= Receiver.order
        or not IsSavedActive(Source)
        or Scope is None
        or Scope.ComponentId != Context.ComponentId
        or Scope.SnapshotId is not None
        or Context.Scopes.get(SourceId) != Scope
        or BodyId != BodyValue.ObjectId
    ):
        raise ValueError("Fusion Move source is not a preceding same scope body")
    CheckExtAnchor(BulkData, Context.Owners, SourceId, Anchor.ObjectId)
    BodyGuid = Anchor.Fields["bodyUuid"]
    BodyName = BodyValue.Fields["userName"]
    if not isinstance(BodyGuid, str) or not isinstance(BodyName, str):
        raise ValueError("Fusion Move body identity or name is not text")
    CheckBodyGuid(BulkData, Context.Owners, BodyId, BodyGuid)
    SelectionValue = Selection(
        id=f"fusion-move-pick-{Context.HistoryId}-{Feature.ObjectId}-{Anchor.ObjectId}",
        name=BodyName,
        path=(),
        query=FreezeMapping(
            {
                "kind": "historical_body",
                "role": "input",
                "source_feature_id": Source.id,
                "native_source_id": SourceId,
                "native_anchor_id": Anchor.ObjectId,
                "native_body_id": BodyId,
                "native_component_id": Context.ComponentId,
                "native_scope_id": Scope.ScopeId,
                "native_history_id": Context.HistoryId,
            }
        ),
        provenance=ParamOrigin(Context.Owners[Backend.ObjectId]),
        attributes=FreezeMapping(
            {
                "fusion.proxy_object_id": Proxy.ObjectId,
                "fusion.body_reference_id": Backend.ObjectId,
            }
        ),
    )
    return SelectionValue, Source


# selected body references must belong to this asset and exact component identity
def CheckMoveScope(
    Graph: Mapping[int, MoveRecord],
    Context: InputContext,
    Backend: MoveRecord,
    AssetId: str,
) -> None:
    Component = Graph.get(Context.ComponentId)
    if Component is None or Component.ClassName != "FusionComponent":
        raise ValueError("Fusion Move component is missing")
    Expected = {
        "assetId": AssetId,
        "scopeEntityIdentifier": Component.Fields["persistentId"],
        "scopeIdType": 2,
        "segmentId": 0,
    }
    if ObjectFields(Backend.Fields["rScope"]) != Expected:
        raise ValueError("Fusion Move target scope differs from its selected component")
