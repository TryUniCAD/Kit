from math import dist as Distance
from math import isfinite as IsFinite

from convert.adapters.solidworks.Core.Rectangle.RectBindings import KPointToleranceMm
from convert.adapters.solidworks.Resolved.ProfileSketch import ProfileSketch
from convert.adapters.solidworks.Sketch.GeometryTypes import KSketchDistance


# an exact scalar must describe the archived perimeter edge selected by its local handles
def ReadRectLength(Profile: ProfileSketch, SavedRow: KSketchDistance) -> float | None:
    (Start, _), (Finish, _) = SavedRow["point_native_ids"]
    EdgeSlots = {Start, Finish}
    Points = Profile.Geometry["points_metres"]
    Length = SavedRow["metres"] * 1000
    if (
        not IsFinite(Length)
        or Length <= 0
        or sum(
            SavedLine["native_id"] >= 0 and set(SavedLine["point_indices"]) == EdgeSlots
            for SavedLine in Profile.Geometry["lines"]
        )
        != 1
        or abs(Distance(Points[Start], Points[Finish]) * 1000 - Length)
        > KPointToleranceMm
    ):
        return None
    return Length
