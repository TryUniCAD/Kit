from collections.abc import Mapping
from dataclasses import dataclass as DataClass


# one closed curve keeps its exact metre points and the owner of its radial size
@DataClass(frozen=True, slots=True)
class TypedCurve:
    KindValue: str
    PointsValue: tuple[tuple[float, float], ...]
    IsFixed: bool
    OwnerValue: Mapping[str, object]
