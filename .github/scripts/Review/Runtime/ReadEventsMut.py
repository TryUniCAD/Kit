from typing import BinaryIO

from Runtime.CountEventMut import CountEventMut


# event payloads may contain credentials so only fixed counters may survive the process boundary
def ReadEventsMut(Stream: BinaryIO, Counts: dict[str, int]) -> None:
    Pending = b""
    IsDiscarding = False
    while Chunk := Stream.read(65536):
        for Index, Piece in enumerate(Chunk.split(b"\n")):
            if Index:
                if not IsDiscarding:
                    CountEventMut(Pending, Counts)
                Pending = b""
                IsDiscarding = False
            if len(Pending) + len(Piece) > 1048576:
                Pending = b""
                IsDiscarding = True
                Counts["oversized_lines"] += 1
            elif not IsDiscarding:
                Pending += Piece
    if Pending and not IsDiscarding:
        Counts["truncated_lines"] += 1
