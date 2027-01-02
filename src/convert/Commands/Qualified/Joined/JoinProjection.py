from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.Joined.PlanJoined import PlanJoined
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.PlanAxis import PlanAxis
from convert.adapters.solidworks.Core.TypedResolved.Joined.ReadJoinedPart import (
    JoinedSolid,
)
from convert.Commands.Qualified.Joined.SetJoinedSizes import (
    ReadJoinBounds,
    SetJoinedSizes,
    SetJoinMetres,
)
from convert.Commands.Qualified.Joined.SplitBounds import JoinScalar
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument

# original native values distinguish adjacent depths which can share a millimetre display
KJoinDepths = "solidworks.join_depths_m"

# explicit originals let translated footprints be restored without retained geometry or source bytes
KJoinBounds = "solidworks.join_bounds_mm"


# validate the complete reference feature before any edit can replace its finite endpoints
def JoinStocks(Plain: CadDocument) -> tuple[ThroughStock, ThroughStock]:
    if len(Plain.feature_timeline) == 3:
        Intent = PlanAxis(Plain)
        return Intent.Plate, Intent.Raised
    return PlanJoined(Plain)


# an editable document carries original design inputs without retaining its solved geometry or archive
def JoinProjection(Plain: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Plate, Raised = JoinStocks(Plain)
    Depths = {Entry.ParameterId: Entry.DepthValue for Entry in (Plate, Raised)}
    return ReplaceValue(
        Plain,
        metadata=FreezeMapping(
            {
                **Plain.metadata,
                KPartLocator: Locator,
                KPartEpoch: Epoch,
                KJoinDepths: Depths,
                KJoinBounds: ReadJoinBounds(Plain),
            }
        ),
    )


# only the joined projection fields may disappear when recovering the current neutral design
def CurrentJoined(Document: CadDocument) -> CadDocument:
    if set(Document.metadata) != {
        "name",
        KPartLocator,
        KPartEpoch,
        KJoinDepths,
        KJoinBounds,
    }:
        raise ValueError(
            "joined edit requires just the original depths bounds and file identity"
        )
    Plain = ReplaceValue(
        Document, metadata=FreezeMapping({"name": Document.metadata["name"]})
    )
    _ = JoinStocks(Plain)
    return Plain


# every original size must be bound to an existing owner before the baseline can be reconstructed
def JoinValues(Record: object, KeysValue: set[str]) -> Mapping[str, object]:
    if not isinstance(Record, Mapping):
        raise ValueError("joined source measurements are missing")
    Values = CastValue(Mapping[str, object], Record)
    if set(Values) != KeysValue:
        raise ValueError(
            "joined source measurements do not identify their original owners"
        )
    return Values


# a missing coordinate cannot be recovered from a possibly moved current sketch
def OriginalBox(Record: object) -> tuple[float, float, float, float]:
    if not isinstance(Record, tuple):
        raise ValueError("joined source bounds require four ordered coordinates")
    LowerX, LowerY, UpperX, UpperY = CastValue(tuple[object, ...], Record)
    return (
        JoinScalar(LowerX),
        JoinScalar(LowerY),
        JoinScalar(UpperX),
        JoinScalar(UpperY),
    )


# rebuilding the two original features together allows a valid new depth to exceed the other original end
def BeforeJoined(Document: CadDocument, Plain: CadDocument) -> CadDocument:
    Depths = JoinValues(
        Document.metadata[KJoinDepths], {Driver.id for Driver in Plain.parameters}
    )
    Bounds = JoinValues(
        Document.metadata[KJoinBounds], {Profile.id for Profile in Plain.sketches}
    )
    BaseDepths = {OwnerId: JoinScalar(Value) for OwnerId, Value in Depths.items()}
    BaseBounds = {OwnerId: OriginalBox(Value) for OwnerId, Value in Bounds.items()}
    return SetJoinedSizes(SetJoinMetres(Plain, BaseDepths), {}, BaseBounds)


# the derived shell must use the same validated contours and depth owners as the edited design
def JoinPreview(Current: CadDocument) -> CadDocument:
    Plain = CurrentJoined(Current)
    Plate, Raised = JoinStocks(Plain)
    Preview = JoinedSolid(Plain, Plate, Raised)
    Preview.assert_valid()
    return Preview
