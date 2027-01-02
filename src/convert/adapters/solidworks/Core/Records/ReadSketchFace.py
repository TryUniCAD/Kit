from convert.adapters.solidworks.Container.Archive import ReadTag
from convert.adapters.solidworks.Core.Records.NativeClass import NativeClass
from convert.adapters.solidworks.Core.Records.ReadFaceOwner import ReadFaceOwner
from convert.adapters.solidworks.Core.Records.ReadLocalOwner import ReadLocalOwner


# the selected local face supplies a graph parent for sketches on modeled faces
def ReadSketchFace(
    DataValue: bytes,
    Classes: tuple[NativeClass, ...],
    Start: int,
    EndValue: int,
    LocalOwner: tuple[int, int, int] | None,
) -> int | None:
    if LocalOwner is None:
        return None
    OwnedData = DataValue[Start:EndValue]
    Producers: set[int] = set()
    for Record in Classes:
        if (
            Record.name != "moCompFace_c"
            or Record.offset < Start
            or Record.offset + 6 + len(Record.name) > EndValue
        ):
            continue
        Offset = Record.offset - Start
        TagValue = ReadTag(OwnedData, Offset)
        LocalValue = ReadLocalOwner(OwnedData, Offset + TagValue.size, len(OwnedData))
        if LocalValue is None or LocalValue[:3] != LocalOwner:
            continue
        FaceOffset = LocalValue[3]
        if OwnedData[FaceOffset : FaceOffset + 1] != b"\0":
            continue
        Result = ReadFaceOwner(OwnedData, FaceOffset + 1)
        if Result is not None:
            Producers.add(Result[0])
    return next(iter(Producers)) if len(Producers) == 1 else None
