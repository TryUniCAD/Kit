from struct import unpack_from as Unpack


# both terminal and trim selections use the same local plane wrapper
def PlaneInputRef(Payload: bytes) -> tuple[int, int] | None:
    Wrapper = b"\xff\xff\x01\x00\x0c\x00moPlaneRef_w"
    Start = Payload.find(Wrapper)
    if Start < 0 or Payload.find(Wrapper, Start + len(Wrapper)) >= 0:
        return None
    Prefix = Start + len(Wrapper) + 83
    if Prefix + 12 > len(Payload) or not Payload.startswith(
        b"\x38\x4a\x00\x00", Prefix
    ):
        return None
    Owner, Stamp = Unpack("<II", Payload, Prefix + 4)
    return (Owner, Stamp) if Owner and Stamp else None
