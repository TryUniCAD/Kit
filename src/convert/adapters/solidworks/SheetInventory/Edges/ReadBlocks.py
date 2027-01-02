from convert.adapters.solidworks.SheetInventory.Edges.EdgeBlock import EdgeBlock
from convert.adapters.solidworks.SheetInventory.Edges.ReadEdgeName import (
    KLabelHeader,
    KViewMarker,
    ReadEdgeName,
)
from convert.adapters.solidworks.SheetInventory.Edges.ReadSegments import ReadSegments


# each label must close exactly one section and account for a distinct saved view
def ReadBlocks(DataValue: bytes, Expected: set[str]) -> tuple[EdgeBlock, ...]:
    Remaining = set(Expected)
    Blocks: list[EdgeBlock] = []
    Lower = 0
    while (Marker := DataValue.find(KViewMarker, Lower)) >= 0:
        NameValue, ModelName, NameOffset, Upper = ReadEdgeName(DataValue, Lower, Marker)
        if NameValue not in Remaining:
            raise ValueError("drawing edge label names a repeated or unknown view")
        Remaining.remove(NameValue)
        CountOffset, Edges = ReadSegments(DataValue, Lower, NameOffset - KLabelHeader)
        Blocks.append(EdgeBlock(NameValue, ModelName, NameOffset, CountOffset, Edges))
        Lower = Upper
    if Remaining or not Blocks:
        raise ValueError("drawing edge labels do not cover all saved views")
    return tuple(Blocks)
