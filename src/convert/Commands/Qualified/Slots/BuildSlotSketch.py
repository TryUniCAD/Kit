from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleRim import (
    CapsuleRim,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import LineGeometry, PointGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.VectorPlane import PlaneVector


# the sketch and solid must share tangent joins while the construction axis stays outside the closed profile
def BuildSlotSketch(
    Points: tuple[tuple[float, float], ...], Radius: float, Start: float
) -> Sketch:
    RimValues = CapsuleRim(Points, Radius, Start)
    LoopIds = ("slot/lower", "slot/end", "slot/upper", "slot/start")
    Boundary = tuple(
        SketchEntity(
            EntityId,
            (
                GeometryKind.KLine
                if isinstance(Operand.Geometry, LineGeometry)
                else GeometryKind.KArcGeometry
            ),
            Operand.Geometry,
        )
        for EntityId, Operand in zip(LoopIds, RimValues, strict=True)
    )
    AxisStart = PlaneVector(*Points[4])
    AxisEnd = PlaneVector(*Points[5])
    Midpoint = PlaneVector(
        AxisStart.x / 2 + AxisEnd.x / 2,
        AxisStart.y / 2 + AxisEnd.y / 2,
    )
    AxisValue = SketchEntity(
        "slot/axis",
        GeometryKind.KLine,
        LineGeometry(AxisStart, AxisEnd),
        construction=True,
    )
    Middle = SketchEntity(
        "slot/middle", GeometryKind.KPoint, PointGeometry(Midpoint), construction=True
    )
    return Sketch(
        id="slot/sketch",
        name="Straight Slot",
        support_plane_id="slot/plane",
        entities=(AxisValue, Middle, *Boundary),
        closed_profile_entity_ids=(LoopIds,),
    )
