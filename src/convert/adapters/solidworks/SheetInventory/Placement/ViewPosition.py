from dataclasses import dataclass as DataClass

from interchange.geometry.Models.VectorSpace import SpaceVector


# the stored model extents and sheet coordinates are both in metres but occupy different frames
@DataClass(frozen=True, slots=True)
class ViewPosition:
    Offset: int
    CenterX: float
    CenterY: float
    Scale: float
    LowerX: float
    LowerY: float
    UpperX: float
    UpperY: float
    ModelCenter: SpaceVector
    ModelMinimum: SpaceVector
    ModelMaximum: SpaceVector
