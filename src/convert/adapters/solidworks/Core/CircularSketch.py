# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Sequence
from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import isclose as IsClose
from re import fullmatch as FullMatch

from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.Format import PART_FORMAT_ID as KPartFormatId
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.OrdinaryRead import KArchiveSupport
from convert.adapters.solidworks.Resolved.Circular.Part import CircularPart
from convert.adapters.solidworks.Resolved.Circular.CircleOnly import CircleOnly
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordProvenance import Provenance, ProvenanceSpan
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector


# every typed neutral record keeps the exact producer span within the selected resolved stream
def CircularSource(
    Stream: str, NativeId: str, Bounds: Sequence[int], Record: str
) -> Provenance:
    First, EndOffset = Bounds
    return Provenance(
        KPartFormatId,
        NativeId,
        spans=(ProvenanceSpan(Stream, First, EndOffset - First, Record),),
    )


# rounded keyword text can corroborate an independently owned diameter without replacing it
def IsDiameterText(
    Value: Parameter, Metres: float, Display: LinearDisplay | None
) -> bool:
    TextValue = Value.attributes.get("source_text")
    ExactMm = Metres * 1000
    if (
        Display is None
        or Display.UnitName != "mm"
        or Display.Decimals is None
        or not 0 <= Display.Decimals <= 12
        or not 0 < ExactMm < 1e12
        or Value.attributes.get("dimension_kind") != "diameter"
        or Value.attributes.get("native_role") != "unresolved"
        or not isinstance(TextValue, str)
    ):
        return False
    Match = FullMatch(r"<MOD-DIAM>([0-9]{1,12}(?:\.([0-9]{1,12}))?)", TextValue)
    if (
        Match is None
        or len(Match[2] or "") > Display.Decimals
        or Value.value.value != float(Match[1])
    ):
        return False
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Millimetres = Decimal(str(ExactMm))
        return Millimetres.quantize(Decimal(1).scaleb(-Display.Decimals)) == Decimal(
            Match[1]
        )


# retain stable public parameter ids once their saved owner name and scalar agree
def BindRoundParam(
    Parameters: tuple[Parameter, ...],
    Owner: str,
    NameValue: str,
    Metres: float,
    Stream: str,
    Offset: int,
    Identity: int,
    Record: str,
    *,
    Display: LinearDisplay | None = None,
) -> Parameter:
    (ParameterValueData,) = tuple(
        Value
        for Value in Parameters
        if Value.owner_id == Owner and Value.name == NameValue
    )
    Existing = ParameterValueData.value
    RequireArch(
        ParameterValueData.role == ParameterRole.DRIVING
        and ParameterValueData.expression is None
        and Existing.kind == ValueKind.LENGTH
        and Existing.unit == "mm"
        and type(Existing.value) in (int, float)
        and (
            IsClose(float(Existing.value), Metres * 1000, rel_tol=0, abs_tol=1e-6)
            or IsDiameterText(ParameterValueData, Metres, Display)
        ),
        True,
        "public circular driving parameter agrees with the owned archive scalar",
    )
    NewValue = ParameterValue(Metres * 1000, ValueKind.LENGTH, "mm")
    return Replace(
        ParameterValueData,
        value=NewValue,
        attributes=(
            FreezeMapping(
                {
                    **ParameterValueData.attributes,
                    "native_value": Metres,
                    "native_unit": "m",
                    "native_role": "driving",
                }
            )
            if Display is not None
            else ParameterValueData.attributes
        ),
        provenance=CircularSource(Stream, str(Identity), (Offset, Offset + 8), Record),
    )


# rebind the already reached principal support using its typed frame and saved feature span
def BindRoundPlane(
    Plane: SupportPlane, Saved: CircularPart | CircleOnly, Stream: str
) -> SupportPlane:
    Datum = Saved.Datum
    RequireArch(
        (Plane.name, Plane.attributes.get("native_object_id")),
        (Datum.NameValue, Datum.FeatureId),
        "circular support matches the reached public datum",
    )
    Point = SpaceVector(*(Value * 1000 for Value in Datum.Geometry.PointMetres))
    Basis = tuple(SpaceVector(*Direction) for Direction in Saved.Support["axes"])
    return Replace(
        Plane,
        transform=Transform(Point, *Basis),
        provenance=CircularSource(
            Stream,
            str(Datum.FeatureId),
            (Datum.Offset, Datum.EndOffset),
            "sketch-support-plane",
        ),
    )


# a missed compatibility profile can only use the marker inside the exact typed circle span
def BindArcMarker(Neutral: Sketch, Saved: CircleOnly, Stream: str) -> SketchEntity:
    ArcValue = Saved.Circle
    StartOffset, EndOffset = ArcValue["span"]
    (Marker,) = tuple(
        Value
        for Value in Neutral.entities
        if Value.construction
        and isinstance(Value.geometry, CircleGeometry)
        and Value.attributes.get("object_index") == ArcValue["native_id"]
        and Value.provenance is not None
        and any(
            SourceSpan.stream == Stream and StartOffset <= SourceSpan.offset < EndOffset
            for SourceSpan in Value.provenance.spans
        )
    )
    return Replace(Marker, construction=False)


# locate the unique retained representation of the typed profile and reconcile its sampled geometry
def BindCircleEdge(
    Neutral: Sketch,
    Saved: CircularPart | CircleOnly,
    Stream: str,
    DisplayDiameter: float | None = None,
) -> SketchEntity:
    if not Neutral.closed_profile_entity_ids and isinstance(Saved, CircleOnly):
        RequireArch(DisplayDiameter is not None, True, "missing circular display owner")
        Entity = BindArcMarker(Neutral, Saved, Stream)
    else:
        ((EntityId,),) = Neutral.closed_profile_entity_ids
        (Entity,) = tuple(Value for Value in Neutral.entities if Value.id == EntityId)
    ArcValue = Saved.Circle
    Center = Saved.Points[ArcValue["center_slot"]]["xy_m"]
    Geometry = CircleGeometry(
        PlaneVector(*(Value * 1000 for Value in Center)),
        ArcValue["radial_metres"] * 1000,
    )
    Existing = Entity.geometry
    RequireArch(
        isinstance(Existing, CircleGeometry)
        and not Entity.construction
        and IsClose(Existing.center.x, Geometry.center.x, rel_tol=0, abs_tol=1e-6)
        and IsClose(Existing.center.y, Geometry.center.y, rel_tol=0, abs_tol=1e-6)
        and (
            IsClose(Existing.radius, Geometry.radius, rel_tol=0, abs_tol=1e-6)
            or (
                DisplayDiameter is not None
                and IsClose(
                    Existing.radius * 2, DisplayDiameter, rel_tol=0, abs_tol=1e-6
                )
            )
        ),
        True,
        "sampled circular profile agrees with its typed member",
    )
    return Replace(
        Entity,
        geometry=Geometry,
        kind=GeometryKind.KCircle,
        provenance=CircularSource(
            Stream,
            str(ArcValue["native_id"]),
            ArcValue["span"],
            "sketch-profile-circle",
        ),
        attributes=FreezeMapping(
            {
                **Entity.attributes,
                "native_segment_id": ArcValue["native_id"],
                "native_member_index": ArcValue["arc_slot"],
                "native_center_slot": ArcValue["center_slot"],
                "native_seam_slot": ArcValue["seam_slot"],
            }
        ),
    )


# the ordered coincidence retains the local point identifier of its external origin
def OriginPointId(Saved: CircularPart | CircleOnly) -> tuple[int, int]:
    (PointId,) = tuple(
        PointValue
        for PointValue in Saved.Coincidence["point_native_ids"]
        if PointValue[0] != Saved.Circle["center_slot"]
    )
    return PointId


# the fixed construction point represents the actual external origin handle reached by coincidence
def BindOriginProxy(
    Neutral: Sketch, Saved: CircularPart | CircleOnly, Stream: str
) -> SketchEntity:
    Reference = Saved.Coincidence["origin_proxy"]
    OriginSlot, PointId = OriginPointId(Saved)
    Point = Saved.Points[OriginSlot]
    return SketchEntity(
        f"{Neutral.id}:origin:{PointId}",
        GeometryKind.KPoint,
        PointGeometry(PlaneVector(*(Value * 1000 for Value in Point["xy_m"]))),
        construction=True,
        fixed=True,
        provenance=CircularSource(
            Stream, str(PointId), Point["span"], "sketch-origin-point"
        ),
        attributes=FreezeMapping(
            {
                "native_point_id": (OriginSlot, PointId),
                "native_origin_feature_id": Reference["feature_id"],
                "native_origin_point_handle": Reference["handle_fields"],
            }
        ),
    )


# both typed relations are attached together preserving the original diameter id and coincidence operand order
def BindRoundSketch(
    Neutral: Sketch,
    Saved: CircularPart | CircleOnly,
    ParameterId: str,
    Stream: str,
    DisplayDiameter: float | None = None,
) -> Sketch:
    Profile = Saved.Profile
    RequireArch(
        (Neutral.name, Neutral.attributes.get("native_object_id")),
        (Profile["name"], Profile["feature_id"]),
        "public circular sketch and its typed owner agree",
    )
    Circle = BindCircleEdge(Neutral, Saved, Stream, DisplayDiameter)
    Origin = BindOriginProxy(Neutral, Saved, Stream)
    RequireArch(
        all(Value.id == Circle.id or Value.construction for Value in Neutral.entities),
        True,
        "circular resolved sketch accounts for all public non-construction entities",
    )
    (Diameter,) = Neutral.constraints
    ReferencesValue = (ConstraintRef(Circle.id),)
    ClosedProfile = Neutral.closed_profile_entity_ids
    RequireArch(
        (Diameter.kind, Diameter.parameter_id, Diameter.references),
        (
            ("diameter", ParameterId, ReferencesValue)
            if ClosedProfile
            else ("distance", ParameterId, ())
        ),
        "public diameter relation uses the reached circle and owned parameter",
    )
    DimValue = Saved.Diameter
    Driving = Replace(
        Diameter,
        kind="diameter",
        references=ReferencesValue,
        driving=True,
        provenance=CircularSource(
            Stream, str(DimValue["native_id"]), DimValue["span"], "sketch-diameter"
        ),
        attributes=FreezeMapping(
            {
                **Diameter.attributes,
                **(
                    {"native_value": DimValue["diameter_m"] * 1000}
                    if DisplayDiameter is not None
                    else {}
                ),
                "native_dimension_id": DimValue["native_id"],
                "native_parameter_object": DimValue["parameter_object"],
                "native_arc_handle": DimValue["arc_handle"],
            }
        ),
    )
    Relation = Saved.Coincidence
    OriginSlot, _ = OriginPointId(Saved)
    References = tuple(
        (
            ConstraintRef(Origin.id)
            if SlotValue == OriginSlot
            else ConstraintRef(Circle.id, "center")
        )
        for SlotValue in Relation["point_indices"]
    )
    Coincidence = SketchRelation(
        f"sldprt:constraint:{Profile['feature_id']}:native-relation:{Relation['offset']}",
        "coincident",
        References,
        provenance=CircularSource(
            Stream,
            str(Relation["offset"]),
            (Relation["offset"], Relation["end"]),
            "sketch-origin-coincidence",
        ),
        attributes=FreezeMapping(
            {
                "native_code": Relation["type_code"],
                "native_point_ids": tuple(Relation["point_native_ids"]),
                "native_point_handles": tuple(Relation["point_handle_objects"]),
                "native_origin_feature_id": Relation["origin_feature"],
            }
        ),
    )
    return Replace(
        Neutral,
        entities=(Circle, Origin),
        closed_profile_entity_ids=((Circle.id,),),
        constraints=(Driving, Coincidence),
        parameter_ids=(ParameterId,),
        provenance=CircularSource(
            Stream,
            str(Profile["feature_id"]),
            (
                Profile["feature_start"],
                (
                    Saved.Boss["offset"]
                    if isinstance(Saved, CircularPart)
                    else Saved.EndOffset
                ),
            ),
            "circular-sketch",
        ),
        attributes=FreezeMapping(
            {
                **Neutral.attributes,
                "support_plane_native_id": Saved.Datum.FeatureId,
                "support_plane_source": KArchiveSupport,
                "unframed_support_plane_native_id": None,
            }
        ),
    )
