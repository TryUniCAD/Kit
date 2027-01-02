from dataclasses import dataclass as DataClass
from typing import Literal, TypeAlias

from interchange.geometry.Models.VectorPlane import PlaneVector


# the fixed anchor and independent length convention both determine the response to a width change
@DataClass(frozen=True, slots=True)
class LineSlot:
    Anchor: PlaneVector
    AnchorMode: Literal["start", "center"]
    Width: float
    Length: float
    LengthMode: Literal["centers", "overall"]
    Heading: float


# a signed angular span keeps the requested travel direction across the angle origin
@DataClass(frozen=True, slots=True)
class CenterArcSlot:
    Center: PlaneVector
    Radius: float
    StartAngle: float
    Sweep: float
    Width: float


# the through point selects the intended arc even when the longer path connects the two end centres
@DataClass(frozen=True, slots=True)
class ThreePointSlot:
    Start: PlaneVector
    Through: PlaneVector
    Finish: PlaneVector
    Width: float


# every standalone slot must preserve which control points the caller supplied
KSlotDesign: TypeAlias = LineSlot | CenterArcSlot | ThreePointSlot
