from collections.abc import Iterator
from itertools import groupby as GroupRuns


# the dynamic header describes each alphabet separately so a repeat never crosses the boundary
def GroupWidths(Widths: tuple[int, ...]) -> Iterator[tuple[int, int, int]]:
    for Width, Group in GroupRuns(Widths):
        Count = sum(1 for _ in Group)
        if Width:
            yield Width, 0, 0
            Count -= 1
        while Count >= 3:
            if Width:
                SpanSize = min(Count, 6)
                yield 16, SpanSize - 3, 2
            elif Count >= 11:
                SpanSize = min(Count, 138)
                yield 18, SpanSize - 11, 7
            else:
                SpanSize = Count
                yield 17, SpanSize - 3, 3
            Count -= SpanSize
        for _ in range(Count):
            yield Width, 0, 0
