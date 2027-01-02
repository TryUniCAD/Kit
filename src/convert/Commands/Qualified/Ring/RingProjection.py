from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Preparation.Ring.PlanRing import PlanRing
from convert.adapters.solidworks.Core.TypedResolved.Ring.RingSolid import RingSolid
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from convert.Commands.Qualified.Ring.SetRingSizes import SetRingSizes
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument

# original millimetre lengths let an edited ring reproduce the source part without storing its archive
KRingLengths = "solidworks.ring_lengths_mm"


# driver identities distinguish the two radii from the extrusion even when lengths coincide
def RingLengths(Plain: CadDocument) -> dict[str, float]:
    return {Driver.id: RequireScalar(Driver.value.value) for Driver in Plain.parameters}


# the original save event and internal locator are inputs to the independent rebuild
def RingProjection(Plain: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    return ReplaceValue(
        Plain,
        metadata=FreezeMapping(
            {
                **Plain.metadata,
                KPartLocator: Locator,
                KPartEpoch: Epoch,
                KRingLengths: RingLengths(Plain),
            }
        ),
    )


# rejecting unrelated projection keys prevents edits from silently discarding native or solved state
def CurrentRing(Document: CadDocument) -> CadDocument:
    if set(Document.metadata) != {"name", KPartLocator, KPartEpoch, KRingLengths}:
        raise ValueError(
            "ring edits require only the three lengths and source identity"
        )
    Plain = ReplaceValue(
        Document, metadata=FreezeMapping({"name": Document.metadata["name"]})
    )
    _ = PlanRing(Plain)
    return Plain


# all three original drivers must be present before the current bore and wall can be restored together
def BeforeRing(Document: CadDocument, Plain: CadDocument) -> CadDocument:
    Record = Document.metadata[KRingLengths]
    if not isinstance(Record, Mapping):
        raise ValueError("ring edit lacks the original lengths")
    Values = CastValue(Mapping[str, object], Record)
    if set(Values) != {Driver.id for Driver in Plain.parameters}:
        raise ValueError("original ring lengths must match all three drivers")
    try:
        Lengths = {Identity: RequireScalar(Value) for Identity, Value in Values.items()}
    except (TypeError, OverflowError) as Error:
        raise ValueError("ring lengths must be finite numbers") from Error
    return SetRingSizes(Plain, Lengths)


# the solid must reflect the validated ring dimensions without carrying the original restoration metadata
def RingPreview(Current: CadDocument) -> CadDocument:
    Preview = RingSolid(CurrentRing(Current))
    Preview.assert_valid()
    return Preview
