from convert.adapters.Fusion.Native.Graph.GraphValues import TextValue
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector


# historical body identity prevents the hole from being rebound to a geometrically similar current or unrelated body
def ReadBodyPick(
    Model: DocumentModel, Proof: HoleIntentProof, BodyTag: FeatureTag
) -> Selection:
    Context = Proof.Context
    Identity = {
        "asset_id": Model.Asset.AssetId,
        "component_id": Context.Component.Fields["persistentId"],
        "body_uuid": Context.DcBody.Fields["bodyUuid"],
        "body_tag": (
            BodyTag.PrimaryId,
            BodyTag.OperationIds,
            BodyTag.SecondaryId,
            BodyTag.ApproachId,
        ),
        "state_id": Proof.Table.StateId,
    }
    return Selection(
        f"{Proof.Feature.Identity}:body",
        TextValue(Context.BodyNode.Fields["userName"]),
        (),
        query={
            "kind": "historical_body",
            "source_feature_id": Context.Extrude.Identity,
            "source_body_identity": Identity,
            "native_body_id": Context.BodyNode.ObjectId,
            "native_anchor_id": Context.DcBody.ObjectId,
        },
    )


# support and point selections preserve the exact bounded predecessor face and physical selected coordinates
def ReadHolePicks(
    Proof: HoleIntentProof,
    Boundary: FaceBoundary,
    BodyPick: Selection,
    FrameValue: Transform,
    Coordinates: PlaneVector,
    Position: SpaceVector,
) -> tuple[Selection, Selection, Selection]:
    FaceTag = HoleOwnerTags(Proof.Table, Boundary.FaceRef)
    Identity = BodyPick.query["source_body_identity"]
    Support = Selection(
        f"{Proof.Feature.Identity}:support",
        "Hole support",
        (),
        query={
            "kind": "historical_face",
            "source_feature_id": Proof.Context.Extrude.Identity,
            "source_body_identity": Identity,
            "body_selection_id": BodyPick.id,
            "frame": FrameValue,
            "face_tag": (
                FaceTag.PrimaryId,
                FaceTag.OperationIds,
                FaceTag.SecondaryId,
                FaceTag.ApproachId,
            ),
        },
    )
    PointPick = Selection(
        f"{Proof.Feature.Identity}:point",
        "Hole position",
        (),
        query={
            "kind": "point_on_historical_face",
            "source_feature_id": Proof.Context.Extrude.Identity,
            "source_body_identity": Identity,
            "support_selection_id": Support.id,
            "position_mode": "non_associative_point",
            "support_uv_mm": Coordinates,
        },
        point=Position,
    )
    return BodyPick, Support, PointPick
