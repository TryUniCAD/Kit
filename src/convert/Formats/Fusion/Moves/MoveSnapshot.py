from collections.abc import Callable
from dataclasses import replace as Replace

from math import isclose as IsClose
from convert.Formats.Fusion.Moves.MoveRecords import ReadMoveRecords
from convert.Formats.Fusion.BodyInputs.InputContext import ReadInputScope
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.MatrixValue import MatrixValue
from convert.Formats.Fusion.HistoryPart import HistoryPart
from convert.Formats.Fusion.Moves.MoveBodies import ReadMoveBodies
from convert.Formats.Fusion.Moves.MoveControls import ReadMoveNodes
from convert.Formats.Fusion.Moves.MoveParams import ReadMoveParams
from convert.Formats.Fusion.Moves.MoveSource import ReadMoveSource
from convert.Formats.Fusion.RecordSpan import RecordSpan
from convert.Formats.Fusion.Topology.BodyEvidence import (
    GetBodyEvidence,
    KBodyInventoryKey,
    LinkBodyRecords,
)
from convert.Formats.Fusion.Topology.BodyInventory import ReadBodyInventory
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumDocument import Capability
from interchange.Features.Move.FeatureBoundMove import BoundMove
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Move.MoveValues import GetMoveValues


# complete translation projection keeps live controls and historical identities alongside independently verified final geometry
def ReadMoveSnap(
    Document: CadDocument,
    BulkData: bytes,
    Spans: tuple[RecordSpan, ...],
    History: HistoryPart,
    Receiver: FeatureStep,
    LoadBlob: Callable[[str], bytes],
) -> CadDocument:
    if Receiver.provenance is None or len(Document.brep_payloads) != 1:
        raise ValueError("Fusion Move has no unique source archive")
    Payload = Document.brep_payloads[0].data
    if Payload is None:
        raise ValueError("Fusion Move source archive bytes are missing")
    Native = ReadDocument(Payload)
    Graph = ReadMoveRecords(Native)
    Context = ReadInputScope(BulkData, Spans, History, Document.feature_timeline)
    if sum(Value.ClassName == "FusionComponent" for Value in Graph.values()) != 1:
        raise ValueError("Fusion Move design space requires one component")
    Feature, Matrix = ReadMoveNodes(Graph, int(Receiver.provenance.native_id))
    SelectionValue, Source = ReadMoveSource(
        Graph, Context, BulkData, Receiver, Feature, Native.Asset.AssetId
    )
    Definition = BoundMove(
        ReadMoveParams(Graph, Document, Receiver, Matrix),
        (SelectionValue.id,),
        "design",
        False,
    )
    FeatureName = Feature.Fields["featureUserName"]
    if not isinstance(FeatureName, str):
        raise ValueError("Fusion Move feature name is not text")
    Updated = Replace(
        Receiver,
        name=FeatureName,
        kind=FeatureKind.KMove,
        definition=Definition,
        selection_ids=(SelectionValue.id,),
        input_feature_ids=tuple(
            dict.fromkeys((*Receiver.input_feature_ids, Source.id))
        ),
    )
    Shift = GetMoveValues(
        Updated,
        Definition,
        {Value.id: Value for Value in Document.parameters},
        {SelectionValue.id: SelectionValue},
    )
    Cached = Matrix.Fields["moveTransform"]
    if not isinstance(Cached, MatrixValue) or Cached.Entries is None:
        raise ValueError("Fusion Move has no explicit cached transform")
    Expected = (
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
    )
    if len(Cached.Entries) != 16 or any(
        not IsClose(First, Second, rel_tol=1e-10, abs_tol=1e-9)
        for First, Second in zip(Cached.Entries, Expected, strict=True)
    ):
        raise ValueError(
            "Fusion Move matrix differs from its live translation parameters"
        )
    BodyValue, Model = ReadMoveBodies(
        Document,
        Context,
        BulkData,
        Spans,
        Updated,
        Source,
        SelectionValue,
        Shift,
        Feature,
        LoadBlob,
    )
    Inventory, _ = ReadBodyInventory(BulkData, Spans, frozenset((Context.ComponentId,)))
    Bodies, Links = LinkBodyRecords((BodyValue,), Inventory[Context.ComponentId])
    return Replace(
        Document,
        feature_timeline=(
            *Document.feature_timeline[:-1],
            Replace(Updated, OutputBodyIds=(BodyValue.id,)),
        ),
        selections=(*Document.selections, SelectionValue),
        bodies=Bodies,
        brep=Model,
        capabilities=Document.capabilities
        | {Capability.KSelections, Capability.KBodyStructure, Capability.KBrep},
        diagnostics=tuple(
            Value
            for Value in Document.diagnostics
            if Value.code != "fusion.extrude.body_unsupported"
        ),
        metadata=FreezeMapping(
            {
                **Document.metadata,
                KBodyInventoryKey: GetBodyEvidence(
                    Context.ComponentId, Inventory[Context.ComponentId], Links
                ),
            }
        ),
    )
