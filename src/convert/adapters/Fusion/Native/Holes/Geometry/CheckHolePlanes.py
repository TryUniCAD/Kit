from math import isclose as IsClose

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleRings import (
    CheckHoleCircle,
    CheckHoleRect,
)
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace


# each planar cap or stock side retains its independently derived perimeter normal and source selected depth
def CheckHolePlane(
    Model: BrepModel, Shape: HoleShape, FaceValue: BrepFace, Surface: PlaneSurface
) -> tuple[tuple[int, int], str]:
    Normal = tuple(
        Value * (1 if FaceValue.same_sense else -1)
        for Value in (Surface.normal.x, Surface.normal.y, Surface.normal.z)
    )
    AxisIndices = tuple(
        Index
        for Index, Value in enumerate(Normal)
        if IsClose(abs(Value), 1, abs_tol=1e-10)
    )
    if len(AxisIndices) != 1 or any(
        abs(Value) > 1e-10
        for Index, Value in enumerate(Normal)
        if Index != AxisIndices[0]
    ):
        raise ValueError("Hole planar face has a nonaxial outward normal")
    AxisValue = AxisIndices[0]
    SignValue = 1 if Normal[AxisValue] > 0 else -1
    Loops = {Value.id: Value for Value in Model.loops}
    Coedges = {Value.id: Value for Value in Model.coedges}
    Edges = {Value.id: Value for Value in Model.edges}
    Curves = {Value.id: Value for Value in Model.curves}
    Circles = tuple(
        LoopId
        for LoopId in FaceValue.loop_ids
        if all(
            isinstance(Curves[Edges[Coedges[UseId].edge_id].curve_id], CircleCurve)
            for UseId in Loops[LoopId].coedge_ids
        )
    )
    if len(Circles) == len(FaceValue.loop_ids):
        if AxisValue != 2 or SignValue != 1 or len(Circles) != 1:
            raise ValueError("Hole floor is not one positively oriented circular cap")
        SameNumbers((Surface.origin.z,), (Shape.Position.z - Shape.HoleDepth,))
        CheckHoleCircle(Model, Shape, Circles[0], Shape.Position.z - Shape.HoleDepth, 1)
        return (3, 1), Circles[0]
    Rectangles = tuple(LoopId for LoopId in FaceValue.loop_ids if LoopId not in Circles)
    if len(Rectangles) != 1 or len(Circles) != (
        1 if AxisValue == 2 and SignValue == 1 else 0
    ):
        raise ValueError("Hole planar face has an unqualified trimming role")
    CheckHoleRect(Model, Shape, FaceValue, Surface, Rectangles[0], AxisValue, SignValue)
    for LoopId in Circles:
        CheckHoleCircle(Model, Shape, LoopId, Shape.Position.z, -1)
    return (AxisValue, SignValue), Rectangles[0]
