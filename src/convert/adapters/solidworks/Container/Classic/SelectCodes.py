from collections import Counter

from convert.adapters.solidworks.Container.Classic.MakeCodes import MakeCodes
from convert.adapters.solidworks.Container.Classic.MakeHeader import MakeHeader
from convert.adapters.solidworks.Container.Classic.TreeLengths import TreeLengths

# the fixed literal alphabet includes two reserved slots when assigning canonical prefixes
KLiteralWidths = (8,) * 144 + (9,) * 112 + (7,) * 24 + (8,) * 8

# fixed distance codes each occupy five bits after the literal alphabet
KFixedCodes = MakeCodes(KLiteralWidths)[:286] + MakeCodes((5,) * 32)


# both candidate trees must pay the same end marker and extra bits before comparing whole bytes
def SelectCodes(
    Symbols: tuple[tuple[int, int, int], ...],
) -> tuple[int, tuple[tuple[int, int], ...], tuple[tuple[int, int], ...]]:
    Counts = Counter(Symbol for Symbol, _, _ in Symbols)
    Literals = TreeLengths(tuple(Counts[Index] for Index in range(286)), 15)
    Distances = TreeLengths(tuple(Counts[Index] for Index in range(286, 316)), 15)
    Header = MakeHeader(Literals, Distances)
    Dynamic = MakeCodes(Literals + (0,) * (286 - len(Literals))) + MakeCodes(Distances)
    Shared = 3 + sum(Width for _, _, Width in Symbols)
    FixedBits = Shared + sum(
        KFixedCodes[Index][1] * Count for Index, Count in Counts.items()
    )
    TreeBits = Shared + sum(Width for _, Width in Header)
    TreeBits += sum(Dynamic[Index][1] * Count for Index, Count in Counts.items())
    if (FixedBits + 7) // 8 <= (TreeBits + 7) // 8:
        return (FixedBits + 7) // 8, (), KFixedCodes
    return (TreeBits + 7) // 8, Header, Dynamic
