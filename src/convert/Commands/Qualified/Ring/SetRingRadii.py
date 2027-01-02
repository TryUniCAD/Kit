from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity


# the radius constraints identify their circles independently of parameter order and loop order
def SetRingRadii(Profile: Sketch, Changes: Mapping[str, float]) -> Sketch:
    Radii: dict[str, float] = {}
    for Relation in Profile.constraints:
        DriverId = Relation.parameter_id
        if Relation.kind == "radius" and DriverId is not None and DriverId in Changes:
            (Reference,) = Relation.references
            Radii[Reference.entity_id] = Changes[DriverId]
    Entities: list[SketchEntity] = []
    for Entity in Profile.entities:
        if Entity.id in Radii:
            Geometry = Entity.geometry
            if not isinstance(Geometry, CircleGeometry):
                raise ValueError("the ring radius must control a circle")
            Circle = ReplaceValue(Geometry, radius=Radii[Entity.id])
            Entity = ReplaceValue(Entity, geometry=Circle)
        Entities.append(Entity)
    return ReplaceValue(Profile, entities=tuple(Entities))
