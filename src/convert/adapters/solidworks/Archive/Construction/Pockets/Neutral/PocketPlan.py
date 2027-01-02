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
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.CheckPocketWall import (
    CheckPocketWall,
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
        CheckPocketWall(self.BossValue.VerticesValue, self.CircleValue)
        if self.EndValue.DepthValue >= self.BossValue.DepthValue:
            raise ValueError("blind pocket must leave a stock floor")
