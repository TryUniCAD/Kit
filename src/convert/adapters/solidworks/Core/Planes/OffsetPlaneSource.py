from dataclasses import dataclass as MakeDataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from interchange.geometry.Models.Transform import Transform


# semantic projection must retain the actual source owners until its complete replacement is validated
@MakeDataClass(frozen=True, slots=True)
class OffsetSource:
    LinkValue: NativeLink
    FeatureValue: ArchiveNode
    GeometryValue: ArchiveNode
    ParentValue: ArchiveNode
    DimensionValue: ArchiveNode
    ParameterValue: ArchiveNode
    DisplayValue: ArchiveNode
    FrameValue: Transform
