from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.Readback.ExactMm import SketchMm
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import LineGeometry, PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter


# each anchored corner coordinate is either the origin or the size that owns its axis
def ReadColdCorner(Point: PlaneVector, Sizes: tuple[Parameter, ...]) -> PlaneVector:
    Values: list[float] = []
    for Coordinate, Driver in zip((Point.x, Point.y), Sizes, strict=True):
        Length = float(Driver.value.value)
        if Coordinate not in (0.0, Length, round(Length * 0.001 * 1000, 12)):
            raise ValueError("SOLIDWORKS cold rectangle corner disagrees with its size")
        Values.append(
            SketchMm(Driver.attributes.get("native_value"), Length)
            if Coordinate
            else 0.0
        )
    return PlaneVector(*Values)


# the axis dimension names one edge while construction binds both of its endpoints
def ReadColdRule(Relation: SketchRelation) -> SketchRelation:
    References = Relation.references
    if Relation.kind in ("distance_x", "distance_y"):
        (EdgeRef,) = References
        References = (
            ConstraintRef(EdgeRef.entity_id, "start"),
            ConstraintRef(EdgeRef.entity_id, "end"),
        )
    return ReplaceValue(
        Relation,
        kind="distance" if References is not Relation.references else Relation.kind,
        references=References,
        attributes=FreezeMapping(),
        provenance=None,
    )


# a saved origin and its coincidence must agree before the writer assigns canonical ids
def ReadColdDims(
    Original: Sketch, Drivers: tuple[Parameter, ...]
) -> tuple[Sketch, tuple[Parameter, ...]]:
    Owned = {Driver.id: Driver for Driver in Drivers}
    Lines = tuple(
        Entity
        for Entity in Original.entities
        if any(Entity.id in LoopIds for LoopIds in Original.closed_profile_entity_ids)
    )
    Datums = tuple(Entity for Entity in Original.entities if Entity not in Lines)
    Anchors = tuple(
        Relation
        for Relation in Original.constraints
        if Relation.kind == "coincident"
        and Relation.attributes.get("inferred") is not True
    )
    if (
        len(Drivers) != 2
        or len(Original.parameter_ids) != 2
        or set(Original.parameter_ids) != set(Owned)
        or len(Original.closed_profile_entity_ids) != 1
        or len(Lines) != 4
        or len(Datums) > 1
        or any(
            Entity.geometry != PointGeometry(PlaneVector(0.0, 0.0)) for Entity in Datums
        )
        or any(
            Driver.attributes.get("native_unit") != "m" or Driver.value.unit != "mm"
            for Driver in Drivers
        )
    ):
        raise ValueError("SOLIDWORKS cold rectangle requires its two typed sizes")
    if Anchors or any(
        "native_origin_feature_id" in Datum.attributes for Datum in Datums
    ):
        if len(Datums) != 1 or len(Anchors) != 1:
            raise ValueError(
                "SOLIDWORKS cold rectangle requires one origin and one anchor"
            )
        Datum = Datums[0]
        Saved = Anchors[0]
        if (
            not Datum.fixed
            or not Datum.construction
            or Datum.attributes.get("native_origin_feature_id") is None
            or Saved.attributes.get("native_code") != 9
            or Saved.suppressed
            or not Saved.driving
            or Saved.parameter_id is not None
            or Saved.references
            != (
                ConstraintRef(Datum.id),
                ConstraintRef(Original.closed_profile_entity_ids[0][0], "start"),
            )
        ):
            raise ValueError("SOLIDWORKS cold rectangle has a conflicting origin")
    elif Datums and Datums[0].attributes.get("external_feature_id") is None:
        raise ValueError("SOLIDWORKS cold rectangle lacks its external reference")
    Sizes = tuple(Owned[DriverId] for DriverId in Original.parameter_ids)
    Edges: list[SketchEntity] = []
    for Entity in Lines:
        Geometry = Entity.geometry
        if type(Geometry) is not LineGeometry:
            raise ValueError("SOLIDWORKS cold rectangle requires four lines")
        Edges.append(
            ReplaceValue(
                Entity,
                geometry=LineGeometry(
                    ReadColdCorner(Geometry.start, Sizes),
                    ReadColdCorner(Geometry.end, Sizes),
                ),
                attributes=FreezeMapping(),
                provenance=None,
            )
        )
    OriginId = f"{Original.id}:origin"
    Anchor = SketchRelation(
        f"{OriginId}:coincident",
        "coincident",
        (
            ConstraintRef(OriginId),
            ConstraintRef(Original.closed_profile_entity_ids[0][0], "start"),
        ),
    )
    return (
        ReplaceValue(
            Original,
            entities=(
                *Edges,
                SketchEntity(
                    OriginId,
                    GeometryKind.KPoint,
                    PointGeometry(PlaneVector(0.0, 0.0)),
                    construction=True,
                    fixed=True,
                ),
            ),
            constraints=(
                *(
                    ReadColdRule(Relation)
                    for Relation in Original.constraints
                    if Relation.attributes.get("inferred") is not True
                    and Relation not in Anchors
                ),
                Anchor,
            ),
            attributes=FreezeMapping(),
            provenance=None,
        ),
        tuple(
            ReplaceValue(
                Driver,
                owner_id=Original.id,
                value=ReplaceValue(
                    Driver.value,
                    value=SketchMm(
                        Driver.attributes.get("native_value"),
                        float(Driver.value.value),
                    ),
                ),
                attributes=FreezeMapping(),
                provenance=None,
            )
            for Driver in Sizes
        ),
    )
