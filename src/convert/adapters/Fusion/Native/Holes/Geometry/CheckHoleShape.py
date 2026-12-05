from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Holes.Geometry.CheckHolePlanes import CheckHolePlane
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleCylinder import CheckHoleCyl
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.brep.Curves.BrepCurves import CircleCurve, LineCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel


# every final face must match the independently authored blind hole rather than only its aggregate measurements
def CheckHoleShape(Model: BrepModel, Shape: HoleShape) -> BrepModel:
    if (len(Model.vertices), len(Model.edges), len(Model.faces), len(Model.loops)) != (
        10,
        14,
        8,
        10,
    ):
        raise ValueError(
            "Hole current topology is outside the bounded blind hole domain"
        )
    Surfaces = {Value.id: Value for Value in Model.surfaces}
    OuterLoops: set[str] = set()
    Roles: list[tuple[int, int]] = []
    for FaceValue in Model.faces:
        Surface = Surfaces[FaceValue.surface_id]
        if isinstance(Surface, PlaneSurface):
            RoleValue, Outer = CheckHolePlane(Model, Shape, FaceValue, Surface)
            Roles.append(RoleValue)
            OuterLoops.add(Outer)
        elif isinstance(Surface, CylinderSurface):
            CheckHoleCyl(Model, Shape, FaceValue, Surface)
        else:
            raise ValueError("Hole current body has an unqualified surface")
    if sorted(Roles) != [(0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1), (3, 1)]:
        raise ValueError(
            "Hole current body does not exhaust its seven distinct planar roles"
        )
    if (
        sum(isinstance(Value, CylinderSurface) for Value in Model.surfaces) != 1
        or sum(isinstance(Value, CircleCurve) for Value in Model.curves) != 2
        or sum(isinstance(Value, LineCurve) for Value in Model.curves) != 12
    ):
        raise ValueError("Hole current body has another carrier census")
    return Replace(
        Model,
        loops=tuple(
            Replace(Value, outer=Value.id in OuterLoops) for Value in Model.loops
        ),
    )
