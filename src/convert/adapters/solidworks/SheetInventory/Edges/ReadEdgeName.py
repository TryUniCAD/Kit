from convert.adapters.solidworks.Archive.Strings.ReadString import ReadString
from convert.adapters.solidworks.Archive.Strings.StringField import (
    KTextByte,
    KTextWideMark,
    KTextWord,
    KTextWordMark,
    KWideEncoding,
    KWideUnitBytes,
)

# the native label separates a printable model name from its numbered drawing view
KViewMarker = "@Drawing View".encode(KWideEncoding)

# the archived wide string marker anchors the model name before the short unit count
KLabelPrefix = KTextByte.pack(KTextWordMark) + KTextWord.pack(KTextWideMark)

# the observed vertex labels have one length byte between the marker and the first model character
KLabelHeader = len(KLabelPrefix) + KTextByte.size


# a non ascii prefix or suffix must never turn a different counted label into a matching substring
def ReadEdgeName(
    DataValue: bytes, Lower: int, Marker: int
) -> tuple[str, str, int, int]:
    Earliest = max(Lower, Marker - KLabelHeader - KWideUnitBytes * (KTextWordMark - 1))
    Header = DataValue.rfind(KLabelPrefix, Earliest, Marker)
    Start = Header + KLabelHeader
    if Header < Lower or Start >= Marker or DataValue[Start - 1] == KTextWordMark:
        raise ValueError("drawing edge label requires a short wide string")
    FieldValue, Upper = ReadString(DataValue, Header)
    Label = FieldValue.TextValue
    ModelName, Delimiter, ViewName = Label.partition("@")
    if (
        not FieldValue.IsUnicode
        or not Label.isascii()
        or not Label.isprintable()
        or not ModelName.strip()
        or not Delimiter
        or Start + len(ModelName) * KWideUnitBytes != Marker
        or not ViewName.removeprefix("Drawing View").isdecimal()
        or DataValue[Upper : Upper + KWideUnitBytes] != bytes(KWideUnitBytes)
    ):
        raise ValueError("drawing edge label requires a complete numbered view")
    return ViewName, ModelName, Start, Upper
