from convert.adapters.solidworks.Archive.Construction.Sketch.Validation.ReadRingPoint import (
    ReadRingPoint,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import PointGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch, SketchEntity


# identical coordinates do not establish that the two loops share an actual fixed construction point
def ReadRingLoops(Profile: Sketch) -> tuple[SketchEntity, SketchEntity, SketchEntity]:
    (Center,) = (
        Entity for Entity in Profile.entities if Entity.kind == GeometryKind.KPoint
    )
    (Fixed,) = (
        RuleValue for RuleValue in Profile.constraints if RuleValue.kind == "fixed"
    )
    if (
        type(Center.geometry) is not PointGeometry
        or Center.fixed is not True
        or Center.construction is not True
        or Center.attributes
        or Fixed.references != (ConstraintRef(Center.id),)
        or Fixed.parameter_id is not None
    ):
        raise ValueError(
            "the ring centre must be an explicitly fixed construction point"
        )
    Point = Center.geometry.point
    _ = ReadRingPoint((Point.x, Point.y))
    for Relation in Profile.constraints:
        if (
            Relation.driving is not True
            or Relation.suppressed is not False
            or Relation.provenance is not None
            or Relation.attributes
        ):
            raise ValueError(
                "ring constraints must be active unextended driving relations"
            )
    Members = {
        Entity.id: Entity for Entity in Profile.entities if Entity.id != Center.id
    }
    First, Second = Members
    if Profile.closed_profile_entity_ids == ((First,), (Second,)):
        return Center, Members[Second], Members[First]
    if Profile.closed_profile_entity_ids != ((Second,), (First,)):
        raise ValueError("the ring requires one closed loop for each circle")
    return Center, Members[First], Members[Second]
