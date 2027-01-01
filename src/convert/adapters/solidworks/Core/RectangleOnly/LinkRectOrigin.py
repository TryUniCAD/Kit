from dataclasses import replace as Replace

from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.RectangleOnly.OriginRuleSpan import OriginRuleSpan
from convert.adapters.solidworks.Core.TypedResolved.OriginOwner import (
    BindOrigin,
    OriginOwner,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep


# the authored sketch can use a different plane from the system origin it references
def LinkRectOrigin(
    Document: CadDocument, Model: NativeModel, Profile: FeatureStep
) -> CadDocument:
    Owner = OriginOwner(Model, Standalone=True)
    if Owner is None or Profile.provenance is None:
        return Document
    Native, DatumId, _, _ = Owner
    Timeline = {Entry.id: Entry for Entry in Document.feature_timeline}
    Origin = Timeline.get(f"sldprt:feature:{Native.object_id}")
    Datum = Timeline.get(f"sldprt:feature:{DatumId}")
    Support = f"sldprt:feature:{Model.sketches[0].support_plane_id}"
    if (
        len(Timeline) != len(Document.feature_timeline)
        or Origin is None
        or Datum is None
        or Origin.provenance is None
        or Origin.suppressed
        or Datum.suppressed
        or not Datum.order < Origin.order < Profile.order
        or Origin.input_feature_ids not in ((), (Datum.id,))
        or Profile.input_feature_ids != (Support,)
        or Support == Origin.id
    ):
        return Document
    SpanValue = OriginRuleSpan(
        Document.sketches[0], Native.object_id, Native.native_stream
    )
    if SpanValue is None:
        return Document
    Orders = {DatumId: Datum.order, Native.object_id: Origin.order}
    Inputs, Proof = BindOrigin(Owner, Native, Orders, [], Origin.provenance)
    if Inputs != [DatumId]:
        return Document
    Timeline[Origin.id] = Replace(
        Origin, input_feature_ids=(Datum.id,), provenance=Proof
    )
    Timeline[Profile.id] = Replace(
        Profile,
        input_feature_ids=(*Profile.input_feature_ids, Origin.id),
        provenance=Replace(
            Profile.provenance, spans=(*Profile.provenance.spans, SpanValue)
        ),
    )
    return Replace(Document, feature_timeline=tuple(Timeline.values()))
