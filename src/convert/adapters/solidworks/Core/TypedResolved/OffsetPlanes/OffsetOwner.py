from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetInput import (
    OffsetInput,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner


# the datum sketch and boss each own a different driving length with the same native name
@DataClass(frozen=True, slots=True)
class OffsetOwner:
    BaseValue: ArchiveNode
    PlaneValue: ArchiveNode
    AxisValue: str
    OffsetValue: OffsetInput
    DistanceValue: DepthOwner
    BossValue: ExtrudeOwner
    RadiusValue: float
    RadialValue: DepthOwner
