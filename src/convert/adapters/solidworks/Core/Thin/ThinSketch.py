from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Thin.ThinSource import ThinSource
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import LocalPointSlot
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.Records.RecordParameter import Parameter


# exact saved constraints must survive open profile projection without inferred closure or solver rules
def MakeThinSketch(Source: ThinSource, Existing: Sketch, Length: Parameter) -> Sketch:
    ProfileId = NativeNodeId(Source.ProfileValue)
    LineValue = Source.LineValue
    LineId = f"sldprt:sketch:{ProfileId}:line:{LineValue.LineFields['f08']}"
    OriginId = NativeNodeId(LineValue.OriginValue)
    ProxyId = f"sldprt:sketch:{ProfileId}:origin:{OriginId}:{LineValue.ProxySlot}"
    Owner = NativeNodeSpan(Source.LinkValue, LineValue.SketchValue)
    LineEntity = SketchEntity(
        LineId,
        GeometryKind.KLine,
        LineValue.GeometryValue,
        provenance=TypedProvenance(Owner, LineId),
        attributes=FreezeMapping(
            {
                "native_fields": LineValue.LineFields,
                "native_line_permanent_id": LineValue.LineFields["f08"],
                "native_line_creation_id": LineValue.LineFields["f0c"],
                "native_point_indices": LineValue.EndpointSlots,
                "typed_archive_owner": {
                    **Owner,
                    "embedded_array": "lines",
                    "row_index": 0,
                },
            }
        ),
    )
    Proxy = SketchEntity(
        ProxyId,
        GeometryKind.KPoint,
        PointGeometry(LineValue.GeometryValue.start),
        construction=True,
        fixed=True,
        provenance=TypedProvenance(
            NativeNodeSpan(Source.LinkValue, LineValue.OriginComponent), ProxyId
        ),
        attributes=FreezeMapping(
            {
                "native_origin_feature_id": OriginId,
                "native_origin_ghost_id": LineValue.OriginComponent.FieldsValue.get(
                    "f20"
                ),
                "native_origin_owner": NativeNodeSpan(
                    Source.LinkValue, LineValue.OriginValue
                ),
                "native_proxy_point_slot": LineValue.ProxySlot,
            }
        ),
    )
    Slots = tuple(
        LocalPointSlot(
            RequireNative(LineValue.Coincidence.get(FieldName), "sgPointHandle")
        )
        for FieldName in ("h1", "h2")
    )
    Coincident = SketchRelation(
        f"sldprt:constraint:{ProfileId}:thin:origin",
        "coincident",
        tuple(
            (
                ConstraintRef(ProxyId)
                if SlotValue == LineValue.ProxySlot
                else ConstraintRef(LineId, "start")
            )
            for SlotValue in Slots
        ),
        provenance=TypedProvenance(Owner, f"{ProfileId}:thin:origin"),
        attributes=FreezeMapping(
            {
                "native_code": 9,
                "native_operand_slots": Slots,
                "typed_archive_owner": {**Owner, "embedded_path": "dims.log_g2[0]"},
            }
        ),
    )
    AxisValue = SketchRelation(
        f"sldprt:constraint:{ProfileId}:thin:axis",
        "horizontal" if LineValue.AxisValue["f80"] == 4 else "vertical",
        (ConstraintRef(LineId),),
        provenance=TypedProvenance(Owner, f"{ProfileId}:thin:axis"),
        attributes=FreezeMapping(
            {
                "native_code": LineValue.AxisValue["f80"],
                "native_raw_line_slot": 0,
                "typed_archive_owner": {**Owner, "embedded_path": "dims.log_g1[0]"},
            }
        ),
    )
    Distance = SketchRelation(
        f"sldprt:constraint:{ProfileId}:thin:length",
        "distance",
        (ConstraintRef(LineId, "start"), ConstraintRef(LineId, "end")),
        parameter_id=Length.id,
        provenance=TypedProvenance(
            NativeNodeSpan(Source.LinkValue, LineValue.DistanceValue),
            f"{ProfileId}:thin:length",
        ),
        attributes=FreezeMapping(
            {"native_code": 1, "native_operand_slots": LineValue.EndpointSlots}
        ),
    )
    return ReplaceValue(
        Existing,
        entities=(LineEntity, Proxy),
        constraints=(Coincident, AxisValue, Distance),
        parameter_ids=(Length.id,),
        closed_profile_entity_ids=(),
        provenance=TypedProvenance(
            NativeNodeSpan(Source.LinkValue, Source.ProfileValue), str(ProfileId)
        ),
        attributes=FreezeMapping(
            {
                **Existing.attributes,
                "typed_thin_open_profile": True,
                "native_sketch_state_words": {
                    FieldName: LineValue.SketchValue.FieldsValue[FieldName]
                    for FieldName in ("f12c", "f128", "f130", "f134")
                },
                "typed_archive_owner": Owner,
            }
        ),
    )
