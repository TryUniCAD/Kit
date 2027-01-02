from math import isclose as IsClose

from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace
from interchange.geometry.Models.VectorSpace import SpaceVector


# reflected face boundaries must remain on their own analytic planes rather than borrowing a separate body carrier
def CheckMirrFace(
    Model: BrepModel, FaceValue: BrepFace, Points: dict[str, SpaceVector]
) -> frozenset[tuple[float, float, float]]:
    Loops = tuple(Value for Value in Model.loops if Value.id in FaceValue.loop_ids)
    UseIds = frozenset(Identity for Value in Loops for Identity in Value.coedge_ids)
    EdgeIds = frozenset(Value.edge_id for Value in Model.coedges if Value.id in UseIds)
    VertexIds = frozenset(
        Identity
        for Value in Model.edges
        if Value.id in EdgeIds
        for Identity in (Value.start_vertex_id, Value.end_vertex_id)
    )
    Boundary = frozenset(
        (Points[Identity].x, Points[Identity].y, Points[Identity].z)
        for Identity in VertexIds
    )
    Surfaces = tuple(
        Value for Value in Model.surfaces if Value.id == FaceValue.surface_id
    )
    if (
        len(Boundary) != 4
        or len(Surfaces) != 1
        or not isinstance(Surfaces[0], PlaneSurface)
    ):
        raise ValueError("mirror result needs four corner planar faces")
    Surface = Surfaces[0]
    Origin = (Surface.origin.x, Surface.origin.y, Surface.origin.z)
    Normal = (Surface.normal.x, Surface.normal.y, Surface.normal.z)
    if (
        sum(Value != 0 for Value in Normal) != 1
        or sum(Value * Value for Value in Normal) != 1
        or any(
            not IsClose(
                sum(
                    (Value - Start) * AxisValue
                    for Value, Start, AxisValue in zip(
                        Point, Origin, Normal, strict=True
                    )
                ),
                0.0,
                abs_tol=1e-8,
            )
            for Point in Boundary
        )
    ):
        raise ValueError(
            "mirror face carrier differs from its aligned physical boundary"
        )
    Coordinates = tuple((Value.x, Value.y, Value.z) for Value in Points.values())
    Center = tuple(
        sum(Value[Index] for Value in Coordinates) / len(Coordinates)
        for Index in range(3)
    )
    if (
        sum(
            (Value - Start) * AxisValue
            for Value, Start, AxisValue in zip(
                next(iter(Boundary)), Center, Normal, strict=True
            )
        )
        <= 0
    ):
        raise ValueError("mirror face normal contradicts outward solid orientation")
    return Boundary
