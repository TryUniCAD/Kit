from dataclasses import dataclass as DataClass
from typing import Literal

from convert.adapters.solidworks.Archive.Construction.Blind.BlindEndInput import (
    BlindEndInput,
)
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)


# the cut needs its own depth and optional radial control while retaining the original stock
@DataClass(frozen=True, slots=True)
class PocketPlan:
    BossValue: BlindPlan
    SketchName: str
    FeatureName: str
    CircleValue: CircleInput
    EndValue: BlindEndInput
    RadialMode: Literal["radius", "diameter"] | None

    # a blind pocket must leave intact walls and a floor in the actual rectangle
    def __post_init__(self) -> None:
        CenterX, CenterY = self.CircleValue.CenterValue
        Radius = self.CircleValue.RadiusValue
        XValues, YValues = zip(*self.BossValue.VerticesValue, strict=True)
        if (
            not min(XValues) < CenterX - Radius < CenterX + Radius < max(XValues)
            or not min(YValues) < CenterY - Radius < CenterY + Radius < max(YValues)
            or self.EndValue.DepthValue >= self.BossValue.DepthValue
        ):
            raise ValueError("blind pocket must lie strictly inside the stock")
