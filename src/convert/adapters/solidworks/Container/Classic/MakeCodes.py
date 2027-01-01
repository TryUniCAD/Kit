# reversing the canonical prefixes lets the bit writer use the same order as numeric fields
def MakeCodes(Widths: tuple[int, ...]) -> tuple[tuple[int, int], ...]:
    Counts = [0] * (max(Widths) + 1)
    for Width in Widths:
        if Width:
            Counts[Width] += 1
    Starts = [0] * len(Counts)
    for Width in range(1, len(Counts)):
        Starts[Width] = (Starts[Width - 1] + Counts[Width - 1]) << 1
    Codes: list[tuple[int, int]] = []
    for Width in Widths:
        if Width:
            Prefix = format(Starts[Width], f"0{Width}b")
            Codes.append((int(Prefix[::-1], 2), Width))
            Starts[Width] += 1
        else:
            Codes.append((0, 0))
    return tuple(Codes)
