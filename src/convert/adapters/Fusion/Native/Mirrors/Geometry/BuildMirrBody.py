from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.BoundingBox import BoundingBox
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.Transform import KTransformIdentity


# plane reflection is derived from the live source profile rather than borrowed from saved result coordinates
def BuildMirrBody(
    Identity: str, Shape: RectGeometry, Height: float
) -> tuple[BrepModel, float, float, BoundingBox]:
    Lines = tuple(
        LineGeometry(
            PlaneVector(-Value.start.x, Value.start.y),
            PlaneVector(-Value.end.x, Value.end.y),
        )
        for Value in Shape.Lines
    )
    return BuildPrism(Identity, KTransformIdentity, Lines, 0.0, Height)
