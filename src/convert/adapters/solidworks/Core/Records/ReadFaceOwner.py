from struct import unpack_from as Unpack

from convert.adapters.solidworks.Container.Archive import KClassTagBit

# face selection framing distinguishes the selected surface from its boundary references
KFaceMarker = bytes.fromhex("7dc39425ad49b2547dc39425ad49b254")


# the selected surface owns the dependency even when its boundary came from earlier features
def ReadFaceOwner(DataValue: bytes, Offset: int) -> tuple[int, int] | None:
    if Offset < 0 or Offset + 40 > len(DataValue):
        return None
    Token, Version, ModeValue, Count, Flags = Unpack("<H4I", DataValue, Offset)
    if not Token & KClassTagBit or (Version, ModeValue, Flags) != (1, 0, 512):
        return None
    if not 2 <= Count <= (len(DataValue) - Offset - 40) // 20:
        return None
    if not DataValue.startswith(KFaceMarker + b"\0\0", Offset + 22):
        return None
    Cursor = Offset + 40
    Producer = FileRef = 0
    for Index in range(Count - 1):
        Surface, Empty, FeatureRef, FileIndex, Owner, Stamp, LocalId = Unpack(
            "<HHHHIIi", DataValue, Cursor
        )
        if (
            not Surface & KClassTagBit
            or Empty
            or not FeatureRef & KClassTagBit
            or not 0 < FileIndex < KClassTagBit
            or not Owner
            or not Stamp
            or LocalId < 0
        ):
            return None
        if Index == 0:
            Producer, FileRef = Owner, FileIndex
        elif FileIndex != FileRef:
            return None
        Cursor += 20
        if (
            Cursor + 6 <= len(DataValue)
            and DataValue.startswith(b"\0" * 4, Cursor)
            and Unpack("<H", DataValue, Cursor + 4)[0] & KClassTagBit
        ):
            Cursor += 4
        if Cursor + 22 > len(DataValue):
            return None
    Return = Unpack("<H5I", DataValue, Cursor)
    if (
        Return[:3] != (0, 0, 0)
        or Return[3] not in (18000, 19000)
        or Return[4:] != (0, 0)
    ):
        return None
    return Producer, Cursor + 22
