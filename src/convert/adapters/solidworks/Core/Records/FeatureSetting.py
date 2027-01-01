from collections.abc import Mapping
from dataclasses import dataclass as DataClass

from interchange.Enums.EnumValues import ValueKind


# a saved choice keeps the span of the object that stores it because it has no dimension
@DataClass(frozen=True, slots=True)
class FeatureSetting:
    Owner: Mapping[str, object]
    NameValue: str
    Number: int | float
    KindValue: ValueKind
    UnitValue: str = ""
