from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorSpace import SpaceVector


# the bore and the outer wall must share one fixed point while retaining distinct circular seams
def RingSection(Profile: Sketch) -> tuple[SpaceVector, float, float]:
    (InnerId,), (OuterId,) = Profile.closed_profile_entity_ids
    (Center,) = (Entity for Entity in Profile.entities if Entity.construction)
    if (
        len(Profile.entities) != 3
        or not Center.fixed
        or not isinstance(Center.geometry, PointGeometry)
    ):
        raise ValueError("the annular solid requires one fixed centre")
    Point = Center.geometry.point
    Radii: list[float] = []
    for MemberId in (InnerId, OuterId):
        (Member,) = (Entity for Entity in Profile.entities if Entity.id == MemberId)
        Circle = Member.geometry
        if (
            Member.construction
            or not isinstance(Circle, CircleGeometry)
            or Circle.center != Point
            or Member.attributes.get("solidworks.center_sketch_entity_id") != Center.id
        ):
            raise ValueError("the annular solid requires concentric profile loops")
        Radii.append(Circle.radius)
    Inner, Outer = Radii
    if not (
        0.0 < Inner < Outer
        and Point.x < Point.x + Inner < Point.x + Outer
        and Point.y - Outer < Point.y < Point.y + Outer
    ):
        raise ValueError("the annular solid requires distinct ordered radii")
    return SpaceVector(Point.x, Point.y, 0.0), Inner, Outer
