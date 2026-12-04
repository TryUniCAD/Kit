from collections.abc import Callable
from dataclasses import replace as Replace

from convert.Formats.Fusion.BodyInputs.InputContext import InputContext
from convert.Formats.Fusion.RecordSpan import RecordSpan
from convert.Formats.Fusion.Extrudes.SolidCreators import IsSavedActive
from convert.Formats.Fusion.NativePlane import KPlaneFeature
from convert.Formats.Fusion.Scales.ConstructionCenter import KWorkPointStep
from convert.Formats.Fusion.Scales.ScaleSeed import ReadScaleSeed
from convert.Formats.Fusion.Sketches.SketchPlacement import KSketchFeature
from convert.Formats.Fusion.Moves.MoveRecords import MoveRecord
from convert.Formats.Fusion.Moves.MoveAsmHistory import CheckMoveCache
from convert.Formats.Fusion.Topology.BodyAsmMap import ReadBodyAsmRef
from convert.Formats.Fusion.Topology.BodyInventory import ReadBodyInventory
from convert.Formats.Fusion.Topology.ResultBody import IndexBodyLinks
from convert.Formats.Fusion.Topology.SolidBodyRecord import MakeSolidRecord
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector


# in place translation preserves the original body identity and must agree with the exact saved asm geometry
def ReadMoveBodies(
    Document: CadDocument,
    Context: InputContext,
    BulkData: bytes,
    Spans: tuple[RecordSpan, ...],
    Feature: FeatureStep,
    Source: FeatureStep,
    SelectionValue: Selection,
    Shift: SpaceVector,
    NativeFeature: MoveRecord,
    LoadBlob: Callable[[str], bytes],
) -> tuple[DesignBody, BrepModel]:
    Inventory, Issues = ReadBodyInventory(
        BulkData, Spans, frozenset((Context.ComponentId,))
    )
    Members = Inventory.get(Context.ComponentId, ())
    BodyId, AnchorId, SourceId = (
        SelectionValue.query[FieldName]
        for FieldName in ("native_body_id", "native_anchor_id", "native_source_id")
    )
    if (
        Issues
        or len(Members) != 1
        or Members[0].ObjectId != BodyId
        or type(BodyId) is not int
        or type(AnchorId) is not int
        or type(SourceId) is not int
    ):
        raise ValueError("Fusion Move does not preserve one selected native body")
    if IndexBodyLinks(BulkData, Context.Owners, frozenset((SourceId,))) != {
        SourceId: (BodyId, AnchorId)
    }:
        raise ValueError("Fusion Move source anchor and final body differ")
    for StepValue in Document.feature_timeline:
        Evidence = StepValue.provenance
        if (
            StepValue.id not in (Feature.id, Source.id)
            and IsSavedActive(StepValue)
            and (
                Evidence is None
                or not Evidence.spans
                or Evidence.spans[0].record_kind
                not in (KSketchFeature, KPlaneFeature, KWorkPointStep)
            )
        ):
            raise ValueError(
                "Fusion Move history contains another active modeling operation"
            )
    Member = Members[0]
    SourceSeed = ReadScaleSeed(Document, Source, Context.ComponentId)
    Origin = SourceSeed.Frame.origin
    Frame = Replace(
        SourceSeed.Frame,
        origin=SpaceVector(Origin.x + Shift.x, Origin.y + Shift.y, Origin.z + Shift.z),
    )
    Geometry = BuildPrism(
        f"fusion-derived-body-{Source.id}",
        Frame,
        SourceSeed.Profile,
        min(0.0, SourceSeed.Depth),
        max(0.0, SourceSeed.Depth),
    )
    Mapping = ReadBodyAsmRef(BulkData, Context.Owners, BodyId, Context.ComponentId)
    SourceGeometry = BuildPrism(
        f"fusion-derived-body-{Source.id}",
        SourceSeed.Frame,
        SourceSeed.Profile,
        min(0.0, SourceSeed.Depth),
        max(0.0, SourceSeed.Depth),
    )
    StartState = NativeFeature.Fields["startModelHS"]
    EndState = NativeFeature.Fields["endModelHS"]
    if type(StartState) is not int or type(EndState) is not int:
        raise ValueError("Fusion Move has no exact history state bounds")
    Ordinal, NameEvidence = CheckMoveCache(
        LoadBlob(Mapping.FileName),
        StartState,
        EndState,
        Mapping.Handle,
        Mapping.Handles,
        SourceGeometry[0],
        Geometry[0],
        SourceSeed.CurveTags,
    )
    BodyValue, Model = MakeSolidRecord(
        f"fusion-derived-body-{Source.id}",
        Member.Name,
        Feature,
        Geometry,
        Context.Owners,
        (BodyId, AnchorId),
        Member.CollectionId,
        "source_profile_translation",
    )
    return (
        Replace(
            BodyValue,
            attributes=FreezeMapping(
                {
                    **BodyValue.attributes,
                    "fusion.move_source_feature_id": Source.id,
                    "fusion.asm_body_ordinal": Ordinal,
                    "fusion.asm_body_handle": Mapping.Handle,
                    "fusion.asm_history_member": Mapping.FileName,
                    "fusion.move.copy": False,
                    "fusion.move.asm_nested_names": NameEvidence,
                    "fusion.move.start_model_history_state": StartState,
                    "fusion.move.end_model_history_state": EndState,
                }
            ),
        ),
        Model,
    )
