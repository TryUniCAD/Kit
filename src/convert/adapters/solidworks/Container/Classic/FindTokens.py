from collections.abc import Iterator

# the default history and hash tables both use fifteen address bits
KWindowSize = 1 << 15

# the refill boundary reserves a maximum match and the following dictionary entry
KLookahead = 258 + 3 + 1

# a candidate must survive the next window slide even at the refill boundary
KMaxDistance = KWindowSize - KLookahead


# absolute offsets preserve chain order across slides without moving the dictionary
def LinkTripleMut(
    Payload: bytes, Offset: int, Heads: list[int], Links: list[int]
) -> int:
    Bucket = (
        (Payload[Offset] << 10) ^ (Payload[Offset + 1] << 5) ^ Payload[Offset + 2]
    ) & (KWindowSize - 1)
    Previous = Heads[Bucket]
    Links[Offset % KWindowSize] = Previous
    Heads[Bucket] = Offset
    return Previous


# only the newest candidate can match at the exact distance limit
def ChooseMatch(
    Payload: bytes, Cursor: int, BaseIndex: int, Candidate: int, Links: list[int]
) -> tuple[int, int]:
    Maximum = min(258, len(Payload) - Cursor)
    Length, Distance = 2, 0
    for Depth in range(4):
        GapSize = Cursor - Candidate
        if (
            Candidate <= BaseIndex
            or GapSize > KMaxDistance
            or (Depth > 0 and GapSize == KMaxDistance)
        ):
            break
        Count = 0
        while Count < Maximum and Payload[Cursor + Count] == Payload[Candidate + Count]:
            Count += 1
        if Count > Length:
            Length, Distance = Count, GapSize
            if Length >= min(8, Maximum):
                break
        Candidate = Links[Candidate % KWindowSize]
    return Length, Distance


# level one skips interior positions of long matches to bound dictionary work
def FindTokens(Payload: bytes) -> Iterator[tuple[int, int]]:
    Heads = [0] * KWindowSize
    Links = [0] * KWindowSize
    BaseIndex = Cursor = 0
    while Cursor + 3 <= len(Payload):
        Buffered = min(len(Payload), BaseIndex + 2 * KWindowSize) - Cursor
        if Buffered < KLookahead and Cursor >= BaseIndex + KWindowSize + KMaxDistance:
            BaseIndex += KWindowSize
        Candidate = LinkTripleMut(Payload, Cursor, Heads, Links)
        Length, Distance = ChooseMatch(Payload, Cursor, BaseIndex, Candidate, Links)
        if not Distance:
            yield Payload[Cursor], 0
            Cursor += 1
            continue
        yield Length, Distance
        if Length <= 4 and Cursor + Length + 3 <= len(Payload):
            for Offset in range(Cursor + 1, Cursor + Length):
                _ = LinkTripleMut(Payload, Offset, Heads, Links)
        Cursor += Length
    for Value in Payload[Cursor:]:
        yield Value, 0
