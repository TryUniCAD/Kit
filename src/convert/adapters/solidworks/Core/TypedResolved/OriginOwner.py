from collections.abc import Mapping
from dataclasses import replace as Replace
from typing import TypeAlias

from convert.adapters.solidworks.Core.Native import NativeFeature, NativeModel
from interchange.Records.RecordProvenance import Provenance, ProvenanceSpan

# the native origin row and its datum must travel with the exact reference span
KOriginLink: TypeAlias = tuple[NativeFeature, int, ProvenanceSpan]


# the system origin has its own saved datum reference even when the authored sketch uses another
def OriginOwner(Model: NativeModel) -> KOriginLink | None:
    if len(Model.sketches) != 1:
        return None
    (SketchValue,) = Model.sketches
    Rectangle = SketchValue.rectangle
    if Rectangle is None or not Rectangle.IsTerminalBaseBoss:
        return None
    Origin = Rectangle.Origin
    Support = Origin.Support
    Owners = tuple(
        Feature for Feature in Model.features if Feature.object_id == Origin.FeatureId
    )
    if len(Owners) != 1:
        return None
    (Owner,) = Owners
    Offset = Support.FeatureOffset
    if (
        Owner.name != Origin.NameValue
        or Owner.native_stream != SketchValue.native_stream
        or Owner.native_offset is None
        or Owner.native_end is None
        or not Owner.native_offset <= Offset <= Owner.native_end - 4
        or not Origin.Offset <= Offset <= Origin.EndOffset - 4
        or sum(
            Plane.principal and Plane.object_id == Support.FeatureId
            for Plane in Model.planes
        )
        != 1
    ):
        return None
    return (
        Owner,
        Support.FeatureId,
        ProvenanceSpan(Owner.native_stream, Offset, 4, "origin-support-reference"),
    )


# timeline dependencies should retain the source span only when the earlier datum is published
def BindOrigin(
    OriginLink: KOriginLink | None,
    Feature: NativeFeature,
    OrderById: Mapping[int, int],
    Inputs: list[int],
    Proof: Provenance,
) -> tuple[list[int], Provenance]:
    if OriginLink is not None and Feature is OriginLink[0]:
        _, DatumId, SpanValue = OriginLink
        Order = OrderById[Feature.object_id]
        if OrderById.get(DatumId, Order) < Order:
            return [DatumId], Replace(Proof, spans=Proof.spans + (SpanValue,))
    return Inputs, Proof
