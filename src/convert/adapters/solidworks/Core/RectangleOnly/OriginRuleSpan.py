from interchange.geometry.Models.Sketch import Sketch
from interchange.Records.RecordProvenance import ProvenanceSpan


# a sketch depends on the system origin only through a proved active point coincidence
def OriginRuleSpan(
    SketchValue: Sketch, OwnerId: int, Stream: str
) -> ProvenanceSpan | None:
    Proxies = tuple(
        Entity
        for Entity in SketchValue.entities
        if Entity.attributes.get("native_origin_feature_id") == OwnerId
    )
    Rules = tuple(
        Relation
        for Relation in SketchValue.constraints
        if Relation.attributes.get("native_origin_feature_id") == OwnerId
    )
    if len(Proxies) != 1 or len(Rules) != 1:
        return None
    Proxy, Relation = Proxies[0], Rules[0]
    if (
        not Proxy.fixed
        or not Proxy.construction
        or Relation.suppressed
        or Relation.kind != "coincident"
        or not any(Operand.entity_id == Proxy.id for Operand in Relation.references)
        or Relation.provenance is None
        or len(Relation.provenance.spans) != 1
    ):
        return None
    (Source,) = Relation.provenance.spans
    if Source.stream != Stream or Source.record_kind != "sketch-origin-coincidence":
        return None
    return Source
