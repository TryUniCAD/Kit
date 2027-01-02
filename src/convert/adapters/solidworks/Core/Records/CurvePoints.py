from collections.abc import Mapping
from dataclasses import dataclass as DataClass


# entered curve points stay with the span of the saved object that lists them
@DataClass(frozen=True, slots=True)
class CurvePoints:
    Owner: Mapping[str, object]
    Metres: tuple[tuple[float, float, float], ...]
