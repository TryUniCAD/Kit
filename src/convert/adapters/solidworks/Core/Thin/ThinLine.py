from collections.abc import Mapping
from dataclasses import dataclass as MakeDataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from interchange.geometry.Models.GeometryCurves import LineGeometry


# an open line keeps its actual origin proxy and three saved rule identities
@MakeDataClass(frozen=True, slots=True)
class ThinLine:
    SketchValue: ArchiveNode
    GeometryValue: LineGeometry
    LineFields: Mapping[str, object]
    AxisValue: Mapping[str, object]
    Coincidence: Mapping[str, object]
    DistanceValue: ArchiveNode
    LengthParameter: ArchiveNode
    OriginValue: ArchiveNode
    OriginComponent: ArchiveNode
    ProxySlot: int
    EndpointSlots: tuple[int, int]
