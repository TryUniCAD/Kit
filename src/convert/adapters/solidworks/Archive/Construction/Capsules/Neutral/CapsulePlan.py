from dataclasses import dataclass as DataClass


# the sketch and blind boss must share the same six authored points before persistent identities are allocated
@DataClass(frozen=True, slots=True)
class CapsulePlan:
    NameValue: str
    ConfigName: str
    PlaneName: str
    SketchName: str
    FeatureName: str
    DepthValue: float
    PointValues: tuple[tuple[float, float], ...]
    AxisValue: str
    IsReversed: bool = False
