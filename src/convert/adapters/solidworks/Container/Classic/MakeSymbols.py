from collections.abc import Iterable, Iterator


# literal and distance symbols share a sequence while their extra bits retain wire order
def MakeSymbols(Tokens: Iterable[tuple[int, int]]) -> Iterator[tuple[int, int, int]]:
    for Length, Distance in Tokens:
        if not Distance:
            yield Length, 0, 0
            continue
        if Length == 258:
            yield 285, 0, 0
        else:
            Offset = Length - 3
            Width = max(0, Offset.bit_length() - 3)
            yield 257 + 4 * Width + (Offset >> Width), Offset % (1 << Width), Width
        Offset = Distance - 1
        Width = max(0, Offset.bit_length() - 2)
        yield 286 + 2 * Width + (Offset >> Width), Offset % (1 << Width), Width
    yield 256, 0, 0
