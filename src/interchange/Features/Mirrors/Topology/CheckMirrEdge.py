from math import isclose as IsClose

from interchange.brep.Curves.BrepCurves import LineCurve
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepEdge
from interchange.geometry.Models.VectorSpace import SpaceVector


# matching vertex boxes cannot conceal edge carriers that no longer describe their actual endpoint geometry
def CheckMirrEdge(
    Model: BrepModel, EdgeValue: BrepEdge, Points: dict[str, SpaceVector]
) -> None:
    Curves = tuple(Value for Value in Model.curves if Value.id == EdgeValue.curve_id)
    if len(Curves) != 1 or not isinstance(Curves[0], LineCurve) or EdgeValue.degenerate:
        raise ValueError("mirror requires exact straight nondegenerate edges")
    Curve = Curves[0]
    for Identity, Param in (
        (EdgeValue.start_vertex_id, EdgeValue.start_parameter),
        (EdgeValue.end_vertex_id, EdgeValue.end_parameter),
    ):
        Point = Points[Identity]
        if any(
            not IsClose(Actual, Origin + Direction * Param, abs_tol=1e-8, rel_tol=1e-10)
            for Actual, Origin, Direction in zip(
                (Point.x, Point.y, Point.z),
                (Curve.origin.x, Curve.origin.y, Curve.origin.z),
                (Curve.direction.x, Curve.direction.y, Curve.direction.z),
                strict=True,
            )
        ):
            raise ValueError("mirror edge carrier disagrees with its physical vertices")
