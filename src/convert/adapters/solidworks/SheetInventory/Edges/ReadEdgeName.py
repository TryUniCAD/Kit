# the native label separates a printable model name from its numbered drawing view
KViewMarker = "@Drawing View".encode("utf-16le")


# the published label spans consecutive printable characters in little endian wide text
def IsLabelChar(DataValue: bytes, Offset: int) -> bool:
    return (
        Offset + 2 <= len(DataValue)
        and 32 <= DataValue[Offset] <= 126
        and DataValue[Offset + 1] == 0
    )


# both boundaries exclude the complete label from the neighbouring vertex sections
def ReadEdgeName(
    DataValue: bytes, Lower: int, Marker: int
) -> tuple[str, str, int, int]:
    Start = Marker
    while Start >= Lower + 2 and IsLabelChar(DataValue, Start - 2):
        Start -= 2
        if DataValue[Start] == ord("@"):
            raise ValueError("drawing edge label has multiple separators")
    ModelName = DataValue[Start:Marker].decode("utf-16le")
    if not ModelName.strip():
        raise ValueError("drawing edge label requires a model name")
    Digits = Marker + len(KViewMarker)
    Upper = Digits
    while IsLabelChar(DataValue, Upper):
        if not ord("0") <= DataValue[Upper] <= ord("9"):
            raise ValueError("drawing edge label requires an exact numbered view")
        Upper += 2
    if Upper == Digits:
        raise ValueError("drawing edge label has no view number")
    return DataValue[Marker + 2 : Upper].decode("utf-16le"), ModelName, Start, Upper
