from itertools import product as CrossValues
from math import copysign as CopySign

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.brep.Curves.BrepCurves import CircleCurve, LineCurve
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace


# circular trimming loops must retain their exact center radius plane and material winding
def CheckHoleCircle(
    Model: BrepModel, Shape: HoleShape, LoopId: str, Height: float, Winding: int
) -> None:
    LoopValue = next(Value for Value in Model.loops if Value.id == LoopId)
    if len(LoopValue.coedge_ids) != 1:
        raise ValueError("Hole circular trim is not one complete periodic edge")
    UseValue = next(
        Value for Value in Model.coedges if Value.id == LoopValue.coedge_ids[0]
    )
    EdgeValue = next(Value for Value in Model.edges if Value.id == UseValue.edge_id)
    Curve = next(Value for Value in Model.curves if Value.id == EdgeValue.curve_id)
    if not isinstance(Curve, CircleCurve):
        raise ValueError("Hole circular trim lacks its analytic circle")
    SameNumbers(
        (Curve.center.x, Curve.center.y, Curve.center.z, Curve.radius),
        (Shape.Position.x, Shape.Position.y, Height, Shape.Radius),
    )
    Direction = (
        CopySign(1, EdgeValue.end_parameter - EdgeValue.start_parameter)
        * (-1 if UseValue.reversed else 1)
        * Curve.axis.z
    )
    SameNumbers((Direction,), (Winding,))


# stock perimeters must enumerate every actual box corner and follow their physical outward plane winding
def CheckHoleRect(
    Model: BrepModel,
    Shape: HoleShape,
    FaceValue: BrepFace,
    Surface: PlaneSurface,
    LoopId: str,
    AxisValue: int,
    SignValue: int,
) -> None:
    LoopValue = next(Value for Value in Model.loops if Value.id == LoopId)
    UseValues = {Value.id: Value for Value in Model.coedges}
    Edges = {Value.id: Value for Value in Model.edges}
    Vertices = {Value.id: Value for Value in Model.vertices}
    Curves = {Value.id: Value for Value in Model.curves}
    Starts = tuple(
        Vertices[
            (
                Edges[UseValues[UseId].edge_id].end_vertex_id
                if UseValues[UseId].reversed
                else Edges[UseValues[UseId].edge_id].start_vertex_id
            )
        ].point
        for UseId in LoopValue.coedge_ids
    )
    if len(Starts) != 4 or any(
        not isinstance(Curves[Edges[UseValues[UseId].edge_id].curve_id], LineCurve)
        for UseId in LoopValue.coedge_ids
    ):
        raise ValueError("Hole stock perimeter is not four analytic straight edges")
    Lower = (Shape.Origin.x, Shape.Origin.y, Shape.Origin.z)
    Upper = (
        Shape.Origin.x + Shape.Width,
        Shape.Origin.y + Shape.Depth,
        Shape.Origin.z + Shape.Height,
    )
    Expected = sorted(
        Point
        for Point in CrossValues(*zip(Lower, Upper, strict=True))
        if Point[AxisValue] == (Upper[AxisValue] if SignValue > 0 else Lower[AxisValue])
    )
    Actual = sorted((Point.x, Point.y, Point.z) for Point in Starts)
    SameNumbers(
        tuple(Value for Point in Actual for Value in Point),
        tuple(Value for Point in Expected for Value in Point),
    )
    SurfacePoint = (Surface.origin.x, Surface.origin.y, Surface.origin.z)
    SameNumbers((SurfacePoint[AxisValue],), (Expected[0][AxisValue],))
    Crosses = tuple(
        sum(
            (Point.y, Point.z, Point.x)[Index]
            * (
                Starts[(Offset + 1) % 4].z,
                Starts[(Offset + 1) % 4].x,
                Starts[(Offset + 1) % 4].y,
            )[Index]
            - (Point.z, Point.x, Point.y)[Index]
            * (
                Starts[(Offset + 1) % 4].y,
                Starts[(Offset + 1) % 4].z,
                Starts[(Offset + 1) % 4].x,
            )[Index]
            for Offset, Point in enumerate(Starts)
        )
        for Index in range(3)
    )
    if Crosses[AxisValue] * SignValue <= 0:
        raise ValueError("Hole stock perimeter opposes its outward plane normal")
