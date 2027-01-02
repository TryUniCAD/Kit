from math import dist as Distance
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.SheetInventory.Edges.ModelEdge import ModelEdge
from interchange.geometry.Models.VectorSpace import SpaceVector

# each aligned count precedes its first pair of model points by a fixed header
KEdgeHeader = 20

# consecutive endpoint pairs are separated by the native vertex record width
KEdgeStride = 204

# the last segment needs both triples but no following vertex record
KPairSize = 48

# larger counts fall outside the documented drawing profile
KMaxEdges = 5000


# reject model spans below one nanometre before counting a vertex block as a possible match
KMinimumSpan = 1e-9


# a model segment must have distinct finite endpoints even when its sheet projection collapses
def IsEdgePair(DataValue: bytes, Offset: int) -> bool:
    Values = UnpackFrom("<6d", DataValue, Offset)
    return (
        all(abs(Value) < 1.0 for Value in Values)
        and Distance(Values[:3], Values[3:]) >= KMinimumSpan
    )


# remembering the first invalid pair per stride prevents overlapping candidate counts from repeatedly scanning the same prefix
def ReadSegments(
    DataValue: bytes, Lower: int, Upper: int
) -> tuple[int, tuple[ModelEdge, ...]]:
    Invalid: dict[int, int] = {}
    Found = None
    Minimum = KEdgeHeader + KEdgeStride + KPairSize
    for CountOffset in range(Lower + (-Lower % 4), Upper - Minimum + 1, 4):
        (Count,) = UnpackFrom("<I", DataValue, CountOffset)
        if not 2 <= Count <= KMaxEdges:
            continue
        First = CountOffset + KEdgeHeader
        Final = First + KEdgeStride * (Count - 1)
        Phase = First % KEdgeStride
        if Final + KPairSize > Upper or First <= Invalid.get(Phase, -1) <= Final:
            continue
        Offsets = range(First, Final + 1, KEdgeStride)
        for Offset in Offsets:
            if not IsEdgePair(DataValue, Offset):
                Invalid[Phase] = Offset
                break
        else:
            if Found is not None:
                raise ValueError("drawing view has multiple complete edge blocks")
            Found = CountOffset, Offsets
    if Found is None:
        raise ValueError("drawing view has no complete edge block")
    CountOffset, Offsets = Found
    return CountOffset, tuple(
        ModelEdge(
            Offset,
            SpaceVector(*UnpackFrom("<3d", DataValue, Offset)),
            SpaceVector(*UnpackFrom("<3d", DataValue, Offset + KPairSize // 2)),
        )
        for Offset in Offsets
    )
