from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from interchange.geometry.Models.Transform import Transform


# each generated pocket needs a single source for the stock tool and their two independent controls
@DataClass(frozen=True, slots=True)
class PocketOwner:
    PlanValue: PocketPlan
    FrameValue: Transform
    BossValue: ExtrudeOwner
    CutValue: ExtrudeOwner
    RadialValue: NativeDimension | None
    Locator: str
    Epoch: int
