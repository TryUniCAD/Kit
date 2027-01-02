from convert.adapters.solidworks.Archive.Construction.Sketch.EntityFields import (
    EntityFields,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# positive semicircles use two separate boundary points and a local centre without an explicit normal
def MakeCapArc(
    SketchValue: ArchiveNode,
    PointValues: tuple[ArchiveNode, ...],
    StartIndex: int,
    EndIndex: int,
    CenterIndex: int,
) -> ArchiveNode:
    Fields = EntityFields(SketchValue)
    Fields.update(
        fd4=0,
        seg_tol=-1.0,
        fd8=1,
        fe0=-2,
        fe4=-2,
        fe8=-2,
        fec=-2,
    )
    for FieldName, RoleName, Index in (
        ("fc8", "_start", StartIndex),
        ("fcc", "_end", EndIndex),
        ("fdc", "_center", CenterIndex),
    ):
        Fields[RoleName] = PointValues[Index]
        Fields[FieldName] = Index
        Fields[FieldName + "_s"] = min(Index, 0xFFFF)
    return ArchiveNode(RuntimeClass("sgArc", 1), Fields)
