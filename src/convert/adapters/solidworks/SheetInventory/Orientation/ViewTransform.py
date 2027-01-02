from dataclasses import dataclass as DataClass

from interchange.geometry.Models.VectorSpace import SpaceVector


# the saved flag distinguishes an omitted identity from an explicit rotation with the same effect
@DataClass(frozen=True, slots=True)
class ViewTransform:
    Offset: int
    Direction: SpaceVector
    Explicit: bool
    Matrix: tuple[tuple[float, float, float], ...]
    Translation: SpaceVector
    Factor: float
