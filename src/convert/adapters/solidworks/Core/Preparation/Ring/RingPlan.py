from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)


# the boss and its two driving dimensions must retain the same independent sketch names and geometry
@DataClass(frozen=True, slots=True)
class RingPlan:
    NameValue: str
    ConfigName: str
    PlaneName: str
    AxisValue: str
    SketchName: str
    FeatureName: str
    DepthValue: float
    OuterValue: CircleInput
    InnerValue: CircleInput
    OuterName: str
    InnerName: str
