from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import TextValue
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.HistoryPart import HistoryPart
from convert.Formats.Fusion.Holes.CheckHoleInputs import CheckHoleInputs
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from convert.Formats.Fusion.Holes.ReadHoleParams import ReadHoleParams
from convert.Formats.Fusion.Holes.ReadHolePlace import ReadHolePlace
from convert.Formats.Fusion.Holes.ReadHoleSupport import ReadHoleSupport
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.Hole.BoundHoleValues import GetHoleValues
from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.FeatureExtrude import ExtrudeEnd
from interchange.geometry.Models.Selection import Selection


# only checked source intent replaces its exact existing hole history step while unsupported current geometry and original diagnostics remain explicit
def ReadHoleIntent(
    Document: CadDocument, Model: DocumentModel, History: HistoryPart
) -> CadDocument:
    Graph = BuildGraph(Model)
    Proof, Boundary, BodyTag = ReadHoleSupport(Model, Graph)
    StepValue = Document.feature_timeline[-1]
    Order = ResolveField(
        Graph,
        Proof.Context.Fragment,
        "rCreationOrderFeatures",
        "DcCreationOrderFeatures",
    )
    if (
        StepValue.provenance is None
        or StepValue.provenance.native_id != str(Proof.Feature.ObjectId)
        or History.HistoryId != Order.ObjectId
        or History.OwnerId != Proof.Context.Fragment.ObjectId
        or History.EntryIds
        != (
            Proof.Context.SketchFeature.ObjectId,
            Proof.Context.Extrude.ObjectId,
            Proof.Feature.ObjectId,
        )
        or any(Group.Opaque is not None for Group in Proof.Feature.Groups)
    ):
        raise ValueError("Hole intent does not own the exact terminal source history")
    CheckHoleInputs(Graph, Proof)
    Controls = ReadHoleParams(Document, Graph, Proof, StepValue)
    FrameValue, Coordinates, Position, Direction = ReadHolePlace(Proof, Boundary)
    Sources = tuple(
        Value
        for Value in Document.feature_timeline
        if Value.provenance is not None
        and Value.provenance.native_id == str(Proof.Context.Extrude.ObjectId)
    )
    if len(Sources) != 1 or Document.bodies or Document.brep is not None:
        raise ValueError(
            "Hole partial intent requires one historical source and separately unqualified current geometry"
        )
    Identity = {
        "asset_id": Model.Asset.AssetId,
        "component_id": Proof.Context.Component.Fields["persistentId"],
        "body_uuid": Proof.Context.DcBody.Fields["bodyUuid"],
        "body_tag": (
            BodyTag.PrimaryId,
            BodyTag.OperationIds,
            BodyTag.SecondaryId,
            BodyTag.ApproachId,
        ),
        "state_id": Proof.Table.StateId,
    }
    BodyPick = Selection(
        f"{StepValue.id}:body",
        TextValue(Proof.Context.BodyNode.Fields["userName"]),
        (),
        query={
            "kind": "historical_body",
            "source_feature_id": Sources[0].id,
            "source_body_identity": Identity,
            "native_body_id": Proof.Context.BodyNode.ObjectId,
            "native_anchor_id": Proof.Context.DcBody.ObjectId,
        },
    )
    FaceTag = HoleOwnerTags(Proof.Table, Boundary.FaceRef)
    Support = Selection(
        f"{StepValue.id}:support",
        "Hole support",
        (),
        query={
            "kind": "historical_face",
            "source_feature_id": Sources[0].id,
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
        f"{StepValue.id}:point",
        "Hole position",
        (),
        query={
            "kind": "point_on_historical_face",
            "source_feature_id": Sources[0].id,
            "source_body_identity": Identity,
            "support_selection_id": Support.id,
            "position_mode": "non_associative_point",
            "support_uv_mm": Coordinates,
        },
        point=Position,
    )
    Definition = BoundHole(
        Controls[0],
        Controls[1],
        Controls[2],
        (BodyPick.id,),
        Support.id,
        PointPick.id,
        Direction,
        ExtrudeEnd.KBlind,
        "non_associative_point",
    )
    Updated = Replace(
        StepValue,
        name=TextValue(Proof.Feature.Fields["featureUserName"])
        or TextValue(Proof.Feature.Fields["featureBaseName"]),
        kind=FeatureKind.KHole,
        operation=BooleanOp.KCutOperation,
        input_feature_ids=(Sources[0].id,),
        definition=Definition,
        selection_ids=(BodyPick.id, Support.id, PointPick.id),
        attributes={
            **StepValue.attributes,
            "fusion.hole.intent_profile": "simple_blind_flat_nonassociative_point",
            "fusion.hole.current_body_projection": "unqualified",
            "fusion.hole.native_participant_count": 1,
            "fusion.hole.input_state": Proof.Table.StateId,
            "fusion.hole.end_state": Proof.Feature.Fields["endModelHS"],
        },
    )
    Selections = (*Document.selections, BodyPick, Support, PointPick)
    _ = GetHoleValues(
        Updated,
        Definition,
        {Value.id: Value for Value in Document.parameters},
        {Value.id: Value for Value in Selections},
    )
    return Replace(
        Document,
        feature_timeline=(*Document.feature_timeline[:-1], Updated),
        selections=Selections,
        metadata={
            **Document.metadata,
            "fusion.read_only": True,
            "fusion.hole.intent_scope": "partial; current body and complete native domains unqualified",
        },
    )
