from collections.abc import Mapping
from dataclasses import dataclass as DataClass


# an open arc keeps its centre start and end points with the relations that place them
@DataClass(frozen=True, slots=True)
class TypedArc:
    PointsValue: tuple[tuple[float, float], ...]
    RelationsValue: tuple[tuple[str, tuple[str, ...]], ...]
    OwnerValue: Mapping[str, object]
