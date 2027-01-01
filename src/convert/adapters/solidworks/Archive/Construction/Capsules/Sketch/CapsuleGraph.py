from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# the alternating contour must retain the actual segments despite their separate line and arc storage orders
@DataClass(frozen=True, slots=True)
class CapsuleGraph:
    SketchValue: ArchiveNode
    PointValues: tuple[ArchiveNode, ...]
    LineValues: tuple[ArchiveNode, ...]
    ArcValues: tuple[ArchiveNode, ...]
    BoundaryValue: tuple[ArchiveNode, ...]
