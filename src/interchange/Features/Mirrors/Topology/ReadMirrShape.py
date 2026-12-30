from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Features.Mirrors.Topology.CheckMirrEdge import CheckMirrEdge
from interchange.Features.Mirrors.Topology.ReadMirrFaces import ReadMirrFaces
from interchange.Features.Mirrors.Topology.MirrorShape import MirrorShape
from interchange.Features.Mirrors.Topology.CheckMirrFace import CheckMirrFace


# complete body incidence supplies a reflection witness without relying on names volume summaries or unrelated point sets
def ReadMirrShape(Model: BrepModel, DesignId: str) -> MirrorShape:
    Owned, Faces = ReadMirrFaces(Model, DesignId)
    LoopIds = frozenset(Identity for Value in Faces for Identity in Value.loop_ids)
    Loops = tuple(Value for Value in Model.loops if Value.id in LoopIds)
    UseIds = frozenset(Identity for Value in Loops for Identity in Value.coedge_ids)
    UseValues = tuple(Value for Value in Model.coedges if Value.id in UseIds)
    EdgeIds = frozenset(Value.edge_id for Value in UseValues)
    Edges = tuple(Value for Value in Model.edges if Value.id in EdgeIds)
    VertexIds = frozenset(
        Identity
        for Value in Edges
        for Identity in (Value.start_vertex_id, Value.end_vertex_id)
    )
    Points = {
        Value.id: Value.point for Value in Model.vertices if Value.id in VertexIds
    }
    CurveIds = frozenset(Value.curve_id for Value in Edges)
    SurfaceIds = frozenset(Value.surface_id for Value in Faces)
    if (
        (
            len(LoopIds),
            len(Loops),
            len(UseIds),
            len(UseValues),
            len(EdgeIds),
            len(Edges),
            len(VertexIds),
            len(Points),
            len(CurveIds),
            len(SurfaceIds),
        )
        != (6, 6, 24, 24, 12, 12, 8, 8, 12, 6)
        or any(len(Value.loop_ids) != 1 for Value in Faces)
        or any(not Value.outer or len(Value.coedge_ids) != 4 for Value in Loops)
        or any(Value.pcurve_id for Value in UseValues)
    ):
        raise ValueError("mirror result has unsupported incomplete boundary incidence")
    for EdgeValue in Edges:
        CheckMirrEdge(Model, EdgeValue, Points)
    FacePoints = frozenset(
        CheckMirrFace(Model, FaceValue, Points) for FaceValue in Faces
    )
    Owned.update(
        {
            "loops": LoopIds,
            "coedges": UseIds,
            "edges": EdgeIds,
            "vertices": VertexIds,
            "curves": CurveIds,
            "surfaces": SurfaceIds,
        }
    )
    return MirrorShape(
        Owned,
        frozenset((Value.x, Value.y, Value.z) for Value in Points.values()),
        FacePoints,
    )
