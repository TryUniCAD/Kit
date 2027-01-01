# each branch below the length limit consumes an extra code slot that shorter leaves must release
def FitTreeLengths(
    Pairs: list[tuple[int, int]], Width: int, Limit: int
) -> tuple[int, ...]:
    Lengths = [0] * (Width + len(Pairs))
    Excess = 0
    for Index in reversed(range(len(Pairs))):
        First, Second = Pairs[Index]
        Depth = Lengths[Width + Index] + 1
        if Depth > Limit:
            Excess += 1
            Depth = Limit
        Lengths[First] = Lengths[Second] = Depth
    del Lengths[Width:]
    if Excess:
        Counts = [0] * (Limit + 1)
        for Depth in Lengths:
            Counts[Depth] += 1
        for _ in range(Excess):
            Split = Limit - 1
            while not Counts[Split]:
                Split -= 1
            Counts[Split] -= 1
            Counts[Split + 1] += 2
            Counts[Limit] -= 1
        Depth = Limit
        for Branch in Pairs:
            for Symbol in Branch:
                if Symbol < Width:
                    while not Counts[Depth]:
                        Depth -= 1
                    Lengths[Symbol] = Depth
                    Counts[Depth] -= 1
    return tuple(Lengths)
