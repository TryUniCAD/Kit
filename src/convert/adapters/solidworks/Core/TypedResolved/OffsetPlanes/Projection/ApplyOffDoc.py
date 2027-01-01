from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.OffsetOwner import (
    OffsetOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.Projection.BindOffParams import (
    BindOffParams,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.Projection.BindOffSupport import (
    BindOffSupport,
)
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter


# the datum keeps its positive length control while its side belongs to the feature definition
def BindOffStep(
    Document: CadDocument, Linked: NativeLink, Owner: OffsetOwner, Driver: Parameter
) -> tuple[FeatureStep, SupportPlane]:
    Distance = Owner.OffsetValue.DistanceValue / 0.001
    Signed = -Distance if Owner.OffsetValue.IsReversed else Distance
    Parent, Carrier = BindOffSupport(Document.support_planes, Owner, Driver.id, Signed)
    NativeId = NativeNodeId(Owner.PlaneValue)
    ParentId = f"sldprt:feature:{NativeNodeId(Owner.BaseValue)}"
    (Datum,) = (
        Entry for Entry in Document.feature_timeline if Entry.id == Driver.owner_id
    )
    if (
        Datum.name != Carrier.name
        or Datum.parameter_ids != (Driver.id,)
        or Datum.suppressed
    ):
        raise ValueError("generated plane does not own its distance")
    Definition = RefPlaneFeature(
        Carrier.id, Parent.id, ReplaceValue(Driver.value, value=Signed)
    )
    return (
        ReplaceValue(
            Datum,
            definition=Definition,
            input_feature_ids=(ParentId,),
            provenance=TypedProvenance(
                NativeNodeSpan(Linked, Owner.PlaneValue), str(NativeId)
            ),
        ),
        Carrier,
    )


# a recovered datum may drive only the profile and first body identified by the same archive graph
def ApplyOffDoc(
    Document: CadDocument, Linked: NativeLink, Owner: OffsetOwner
) -> CadDocument:
    (Sketch,) = Document.sketches
    (BodyValue,) = Document.bodies
    Drivers = BindOffParams(Document.parameters, Owner)
    Datum, Carrier = BindOffStep(Document, Linked, Owner, Drivers[0])
    BossId = NativeNodeId(Owner.BossValue.NodeValue)
    if (
        Sketch.support_plane_id != Carrier.id
        or Sketch.parameter_ids != (Drivers[1].id,)
        or BodyValue.final_feature_id != Drivers[2].owner_id
    ):
        raise ValueError("generated offset body lost its local dependencies")
    Attributes = FreezeMapping({**BodyValue.attributes, "native_object_id": BossId})
    return ReplaceValue(
        Document,
        parameters=Drivers,
        feature_timeline=tuple(
            Datum if Entry.id == Datum.id else Entry
            for Entry in Document.feature_timeline
        ),
        support_planes=tuple(
            Carrier if Value.id == Carrier.id else Value
            for Value in Document.support_planes
        ),
        bodies=(ReplaceValue(BodyValue, attributes=Attributes),),
    )
