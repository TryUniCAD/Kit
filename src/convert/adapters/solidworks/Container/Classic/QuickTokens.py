from collections.abc import Iterator

from convert.adapters.solidworks.Container.Classic.FindTokens import (
    KLookahead,
    KMaxDistance,
    KWindowSize,
)


# the quick dictionary indexes four consecutive bytes with a wrapping product on every host
def QuickBucket(Payload: bytes, Cursor: int) -> int:
    WordValue = int.from_bytes(Payload[Cursor : Cursor + 4], "little")
    return (WordValue * 2654435761 & 0xFFFFFFFF) >> 16


# quick matching remembers only the most recent start and never indexes the inside of a match
def QuickTokens(Payload: bytes) -> Iterator[tuple[int, int]]:
    Heads = [0] * 65536
    BaseIndex = Cursor = 0
    while Cursor + 4 <= len(Payload):
        Filled = BaseIndex + 2 * KWindowSize
        Buffered = min(len(Payload), Filled) - Cursor
        if Buffered < KLookahead and Cursor >= BaseIndex + KWindowSize + KMaxDistance:
            BaseIndex += KWindowSize
            if Filled < len(Payload):
                Heads[QuickBucket(Payload, Cursor - 1)] = Cursor - 1
        Bucket = QuickBucket(Payload, Cursor)
        Previous = max(BaseIndex, Heads[Bucket])
        Heads[Bucket] = Cursor
        GapSize = Cursor - Previous
        Length = 0
        if 0 < GapSize <= KMaxDistance:
            Maximum = min(258, len(Payload) - Cursor)
            while (
                Length < Maximum
                and Payload[Cursor + Length] == Payload[Previous + Length]
            ):
                Length += 1
        if Length >= 4:
            yield Length, GapSize
            Cursor += Length
        else:
            yield Payload[Cursor], 0
            Cursor += 1
    for Value in Payload[Cursor:]:
        yield Value, 0
