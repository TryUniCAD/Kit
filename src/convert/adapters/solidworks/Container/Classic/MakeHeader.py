from collections import Counter

from convert.adapters.solidworks.Container.Classic.GroupWidths import GroupWidths
from convert.adapters.solidworks.Container.Classic.MakeCodes import MakeCodes
from convert.adapters.solidworks.Container.Classic.TreeLengths import TreeLengths

# the prescribed permutation lets the header omit rarely used short code lengths
KWidthOrder = (16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15)


# block selection includes the encoded cost of both alphabets and their shared prefix tree
def MakeHeader(
    Literals: tuple[int, ...], Distances: tuple[int, ...]
) -> tuple[tuple[int, int], ...]:
    Groups = (*GroupWidths(Literals), *GroupWidths(Distances))
    Counts = Counter(Symbol for Symbol, _, _ in Groups)
    Widths = TreeLengths(tuple(Counts[Index] for Index in range(19)), 7)
    Codes = MakeCodes(Widths)
    Padded = Widths + (0,) * (19 - len(Widths))
    Ordered = [Padded[Index] for Index in KWidthOrder]
    while len(Ordered) > 4 and not Ordered[-1]:
        _ = Ordered.pop()
    Header = [(len(Literals) - 257, 5), (len(Distances) - 1, 5), (len(Ordered) - 4, 4)]
    Header.extend((Width, 3) for Width in Ordered)
    for Symbol, Extra, Width in Groups:
        Header.append(Codes[Symbol])
        if Width:
            Header.append((Extra, Width))
    return tuple(Header)
