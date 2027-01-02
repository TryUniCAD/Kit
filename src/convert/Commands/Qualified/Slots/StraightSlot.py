from dataclasses import dataclass as DataClass
from typing import Literal

from interchange.geometry.Models.VectorPlane import PlaneVector


# the supplied length convention determines which dimension remains fixed during width edits
@DataClass(frozen=True, slots=True)
class StraightSlot:
    StartCenter: PlaneVector
    Width: float
    Length: float
    LengthMode: Literal["centers", "overall"]
    Heading: float
    Depth: float
