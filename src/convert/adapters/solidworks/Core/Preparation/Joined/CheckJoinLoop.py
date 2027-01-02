from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch


# every shared corner needs one exact coordinate pair before conversion and after native rectangle ordering
def CheckJoinLoop(Profile: Sketch, Stock: ThroughStock) -> None:
    LocalIds = (
        *(Entity.id for Entity in Profile.entities),
        *(Relation.id for Relation in Profile.constraints),
    )
    if len(set(LocalIds)) != len(LocalIds) or any(
        not Label.strip() for Label in LocalIds
    ):
        raise ValueError(
            "joined sketch members require distinct nonempty local identities"
        )
    Lines = {
        Entity.id: Entity.geometry
        for Entity in Profile.entities
        if type(Entity.geometry) is LineGeometry
    }
    Outline = tuple(Lines[Label] for Label in Profile.closed_profile_entity_ids[0])
    Corners = {(PointX.hex(), PointY.hex()) for PointX, PointY in Stock.VerticesValue}
    for Index, Segment in enumerate(Outline):
        Start, Prior = Segment.start, Outline[Index - 1].end
        if any(Value != 0 and Value * 0.001 == 0 for Value in (Start.x, Start.y)):
            raise ValueError("joined corner loses a nonzero coordinate in metres")
        if (
            Start != Prior
            or float(Start.x).hex() != float(Prior.x).hex()
            or float(Start.y).hex() != float(Prior.y).hex()
            or ((Start.x * 0.001).hex(), (Start.y * 0.001).hex()) not in Corners
        ):
            raise ValueError(
                "joined profile endpoints must coincide exactly in millimetres and metres"
            )
