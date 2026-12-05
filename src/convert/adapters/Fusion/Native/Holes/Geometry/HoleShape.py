from dataclasses import dataclass as MakeDataClass

from interchange.geometry.Models.VectorSpace import SpaceVector


# authored controls define the bounded geometric proof without borrowing native mass caches
@MakeDataClass(frozen=True, slots=True)
class HoleShape:
    Origin: SpaceVector
    Width: float
    Depth: float
    Height: float
    Position: SpaceVector
    Radius: float
    HoleDepth: float

    # invalid geometric domains must refuse before any saved boundary is treated as the intended solid
    def __post_init__(self) -> None:
        if not (
            self.Width > 0
            and self.Depth > 0
            and self.Height > self.HoleDepth > 0
            and self.Radius > 0
            and self.Origin.x + self.Radius
            < self.Position.x
            < self.Origin.x + self.Width - self.Radius
            and self.Origin.y + self.Radius
            < self.Position.y
            < self.Origin.y + self.Depth - self.Radius
            and self.Position.z == self.Origin.z + self.Height
        ):
            raise ValueError("Hole is outside the strictly interior blind axial domain")
