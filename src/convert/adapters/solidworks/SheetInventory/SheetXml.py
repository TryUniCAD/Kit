from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Core.Native import ParseXml


# only the keyword stream may carry a single framing byte before the saved xml
def ReadSheetXml(Payload: bytes, Keywords: bool) -> Element:
    if len(Payload) > 8 * 1024 * 1024:
        raise ValueError("drawing metadata exceeds the stream limit")
    Offset = Payload.find(b"<")
    if Offset != 0 and not (Keywords and Offset == 1):
        raise ValueError("unsupported drawing metadata framing")
    Content = Payload[Offset:]
    if b"\x00" in Content or Content.find(b"<?xml") > 0:
        raise ValueError("drawing metadata must be UTF-8")
    if Content.startswith(b"<?xml"):
        Declaration, Marker, _ = Content.partition(b"?>")
        if not Marker or b'encoding="UTF-8"' not in Declaration:
            raise ValueError("unsupported drawing encoding")
    _ = Content.decode("utf-8")
    return ParseXml(Content)
