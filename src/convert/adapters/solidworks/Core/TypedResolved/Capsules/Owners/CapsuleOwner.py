from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from interchange.geometry.Models.Transform import Transform


# the editable sketch and derived solid must share the same native lengths and supporting feature identities
@DataClass(frozen=True, slots=True)
class CapsuleOwner:
    BossValue: ExtrudeOwner
    PlaneValue: ArchiveNode
    FrameValue: Transform
    AxisValue: str
    PointValues: tuple[tuple[float, float], ...]
    RadiusValue: float
    StartValue: float
