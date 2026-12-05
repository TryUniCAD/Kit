from itertools import product as CrossPoints
from math import isclose as IsClose

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Mirrors.Topology.MirrorShape import MirrorShape


# cached neutral body measures must agree with the complete physical cuboid rather than masking contradictory result bounds
def CheckMirrStats(Document: CadDocument, Identity: str, Shape: MirrorShape) -> None:
    Lower = tuple(min(Point[Index] for Point in Shape.Points) for Index in range(3))
    Upper = tuple(max(Point[Index] for Point in Shape.Points) for Index in range(3))
    Expected = frozenset(CrossPoints(*zip(Lower, Upper, strict=True)))
    if Shape.Points != Expected or len(Shape.Faces) != 6:
        raise ValueError("mirror result is not a complete aligned cuboid")
    Bodies = tuple(Value for Value in Document.bodies if Value.id == Identity)
    if len(Bodies) != 1:
        raise ValueError("mirror result design body identity is ambiguous")
    Counts = Bodies[0].topology
    Bounds = Counts.bounding_box
    if (
        Bounds is None
        or (Bounds.minimum.x, Bounds.minimum.y, Bounds.minimum.z) != Lower
        or (Bounds.maximum.x, Bounds.maximum.y, Bounds.maximum.z) != Upper
        or (
            Counts.solid_count,
            Counts.shell_count,
            Counts.face_count,
            Counts.edge_count,
            Counts.vertex_count,
        )
        != (1, 1, 6, 12, 8)
    ):
        raise ValueError(
            "mirror result design bounds or topology counts contradict physical geometry"
        )
    Width, Depth, Height = (
        Finish - Start for Start, Finish in zip(Lower, Upper, strict=True)
    )
    Volume = Width * Depth * Height
    AreaValue = 2 * (Width * Depth + Width * Height + Depth * Height)
    if (
        Counts.volume is None
        or Counts.surface_area is None
        or not IsClose(Counts.volume, Volume, abs_tol=1e-7, rel_tol=1e-10)
        or not IsClose(Counts.surface_area, AreaValue, abs_tol=1e-7, rel_tol=1e-10)
    ):
        raise ValueError("mirror result design measures contradict physical geometry")
