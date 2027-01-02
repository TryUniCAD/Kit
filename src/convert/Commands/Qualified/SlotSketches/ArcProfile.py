from convert.Commands.Qualified.SlotSketches.ArcShape import ArcShape
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    ThreePointSlot,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.Sketch import Sketch, SketchEntity


# the construction path must survive edits without contributing another edge to the closed profile
def ArcProfile(Design: CenterArcSlot | ThreePointSlot) -> Sketch:
    AxisCurve, *Boundary = ArcShape(Design)
    AxisValue = SketchEntity(
        "slot/axis", GeometryKind.KArcGeometry, AxisCurve, construction=True
    )
    LoopIds = ("slot/outer", "slot/end", "slot/inner", "slot/start")
    Entities = tuple(
        SketchEntity(EntityId, GeometryKind.KArcGeometry, Geometry)
        for EntityId, Geometry in zip(LoopIds, Boundary, strict=True)
    )
    return Sketch(
        id="slot/sketch",
        name="Arc Slot",
        support_plane_id="slot/plane",
        entities=(AxisValue, *Entities),
        closed_profile_entity_ids=(LoopIds,),
    )
