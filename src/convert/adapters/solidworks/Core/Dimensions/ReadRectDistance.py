from math import dist as Distance
from math import isfinite as IsFinite

from convert.adapters.solidworks.Core.RectBindings import KPointToleranceMm
from convert.adapters.solidworks.Resolved.ProfileSketch import ProfileSketch
from convert.adapters.solidworks.Sketch.GeometryTypes import KSketchDistance


# an exact scalar must describe the archived perimeter edge selected by its local handles
def ReadRectDistance(Profile: ProfileSketch, Row: KSketchDistance) -> float | None:
    (Start, _), (End, _) = Row["point_native_ids"]
    Edge = {Start, End}
    Points = Profile.Geometry["points_metres"]
    Length = Row["metres"] * 1000
    if (
        not IsFinite(Length)
        or Length <= 0
        or sum(
            Line["native_id"] >= 0 and set(Line["point_indices"]) == Edge
            for Line in Profile.Geometry["lines"]
        )
        != 1
        or abs(Distance(Points[Start], Points[End]) * 1000 - Length) > KPointToleranceMm
    ):
        return None
    return Length
