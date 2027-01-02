from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Dimensions.ReadDriverName import (
    ReadDriverName,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.Validation.ReadRingPoint import (
    ReadRingPoint,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.CheckViewArgs import (
    CheckViewArgs,
)


# each authored radius keeps its own local text location and leader independent of visual ordering
@DataClass(frozen=True, slots=True)
class RadiusLabel:
    NameValue: str
    TextPoint: tuple[float, float]
    SelectedLeader: int

    # normalize finite sketch coordinates before any owned dimension is created
    def __post_init__(self) -> None:
        CheckViewArgs(False, self.SelectedLeader)
        _ = ReadDriverName(self.NameValue)
        object.__setattr__(self, "TextPoint", ReadRingPoint(self.TextPoint))
