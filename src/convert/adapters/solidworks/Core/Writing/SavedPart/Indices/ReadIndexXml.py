from xml.etree.ElementTree import Element, ParseError, fromstring, tostring


# native index xml must stay within the bounded declaration and element grammar
def ReadIndexXml(BlobValue: bytes) -> Element:
    if b"<!" in BlobValue or len(BlobValue) > 1024 * 1024:
        raise ValueError("the saved part index has unsupported XML framing")
    try:
        return fromstring(BlobValue.decode("utf-8"))
    except (ParseError, UnicodeDecodeError) as Failure:
        raise ValueError("the saved part index contains invalid XML") from Failure


# every saved node and attribute must match the generated typed index tree
def CheckIndexXml(Saved: bytes, Generated: bytes, OwnerRole: str) -> None:
    if tostring(ReadIndexXml(Saved)) != tostring(ReadIndexXml(Generated)):
        raise ValueError(f"the saved {OwnerRole} index differs from its typed owners")
