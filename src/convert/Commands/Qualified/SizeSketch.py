from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from interchange.geometry.Models.GeometryCurves import (
    ArcGeometry,
    CircleGeometry,
    LineGeometry,
)
from interchange.geometry.Models.Sketch import Sketch, SketchEntity, SketchRelation
from interchange.geometry.Models.VectorPlane import PlaneVector

# stale coordinates must fail because a partial edit would carry two different intentions
KSizeMismatch = "Measured part JSON geometry disagrees with its driving dimension"


# an anchored corner moves only when the edited dimension owns that coordinate
def MoveStation(Station: float, Before: float, After: float) -> float:
    if Station not in (0.0, Before):
        raise ValueError(KSizeMismatch)
    return After if Station == Before else Station


# circles store half of a diameter driver while the arc also places its centre by its radius
def SizeRound(
    Entity: SketchEntity, KindValue: str, Before: float, After: float
) -> SketchEntity:
    Geometry = Entity.geometry
    Divisor = 2 if KindValue == "diameter" else 1
    if type(Geometry) is CircleGeometry and Geometry.radius == Before / Divisor:
        return ReplaceValue(
            Entity, geometry=ReplaceValue(Geometry, radius=After / Divisor)
        )
    if (
        type(Geometry) is ArcGeometry
        and KindValue == "radius"
        and Geometry.radius == Before
        and Geometry.center == PlaneVector(0.0, Before)
    ):
        return ReplaceValue(
            Entity,
            geometry=ReplaceValue(
                Geometry, center=PlaneVector(0.0, After), radius=After
            ),
        )
    raise ValueError(KSizeMismatch)


# opposite edges share the sized axis so every line moves with its measured edge
def SizeLine(
    Entity: SketchEntity, IsWidth: bool, Before: float, After: float
) -> SketchEntity:
    Geometry = Entity.geometry
    if type(Geometry) is not LineGeometry:
        return Entity
    return ReplaceValue(
        Entity,
        geometry=LineGeometry(
            *(
                (
                    PlaneVector(MoveStation(Point.x, Before, After), Point.y)
                    if IsWidth
                    else PlaneVector(Point.x, MoveStation(Point.y, Before, After))
                )
                for Point in (Geometry.start, Geometry.end)
            )
        ),
    )


# one driving relation changes only the geometry that its own references govern
def SizeRelation(
    Original: Sketch, Relation: SketchRelation, Before: float, After: float
) -> Sketch:
    OwnerId = Relation.references[0].entity_id
    (Owner,) = (Entity for Entity in Original.entities if Entity.id == OwnerId)
    if Relation.kind in ("radius", "diameter"):
        Changed = SizeRound(Owner, Relation.kind, Before, After)
        return ReplaceValue(
            Original,
            entities=tuple(
                Changed if Entity is Owner else Entity for Entity in Original.entities
            ),
        )
    if Relation.kind != "distance" or type(Owner.geometry) is not LineGeometry:
        raise ValueError(KSizeMismatch)
    IsWidth = Owner.geometry.start.y == Owner.geometry.end.y
    return ReplaceValue(
        Original,
        entities=tuple(
            SizeLine(Entity, IsWidth, Before, After) for Entity in Original.entities
        ),
    )


# sketch coordinates must follow their dimensions because construction checks both representations
def SizeSketch(
    Original: Sketch, Before: Mapping[str, float], After: Mapping[str, float]
) -> Sketch:
    for Relation in Original.constraints:
        if Relation.parameter_id is not None:
            Original = SizeRelation(
                Original,
                Relation,
                Before[Relation.parameter_id],
                After[Relation.parameter_id],
            )
    return Original
