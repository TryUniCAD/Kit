from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleRings import CheckHoleCircle
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleState import ReadHoleState
from convert.adapters.Fusion.Native.Holes.Geometry.MapHoleBody import (
    MapHoleEdges,
    MapHoleFaces,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface


# the cached cutting tool must independently reproduce the authored radius selected placement and blind axial depth
def CheckHoleTool(Table: LiveTable, Shape: HoleShape) -> None:
    State = ReadHoleState(Table, 1)
    Geometry = MapHoleFaces(
        State, "fusion-hole-tool", MapHoleEdges(State, "fusion-hole-tool")
    )
    if (
        len(Geometry.faces),
        len(Geometry.edges),
        len(Geometry.vertices),
        len(Geometry.loops),
    ) != (3, 2, 2, 4):
        raise ValueError("Hole tool has an unqualified cylindrical topology")
    Surfaces = {Value.id: Value for Value in Geometry.surfaces}
    CapHeights: set[float] = set()
    Cylinders = 0
    for FaceValue in Geometry.faces:
        Surface = Surfaces[FaceValue.surface_id]
        if isinstance(Surface, CylinderSurface):
            if not FaceValue.same_sense or len(FaceValue.loop_ids) != 2:
                raise ValueError("Hole tool cylinder has another outward orientation")
            SameNumbers(
                (Surface.origin.x, Surface.origin.y, Surface.radius),
                (Shape.Position.x, Shape.Position.y, Shape.Radius),
            )
            Cylinders += 1
            continue
        if not isinstance(Surface, PlaneSurface) or len(FaceValue.loop_ids) != 1:
            raise ValueError("Hole tool cap is outside the planar circular profile")
        SignValue = Surface.normal.z * (1 if FaceValue.same_sense else -1)
        Height = (
            Shape.Position.z if SignValue > 0 else Shape.Position.z - Shape.HoleDepth
        )
        SameNumbers((abs(SignValue), Surface.origin.z), (1, Height))
        CheckHoleCircle(Geometry, Shape, FaceValue.loop_ids[0], Height, int(SignValue))
        CapHeights.add(Height)
    if Cylinders != 1 or len(CapHeights) != 2:
        raise ValueError("Hole tool omits a selected axial station")
