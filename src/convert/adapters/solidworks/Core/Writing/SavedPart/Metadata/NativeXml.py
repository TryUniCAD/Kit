from io import BytesIO
from xml.etree.ElementTree import Element
from xml.sax.saxutils import XMLGenerator
from xml.sax.xmlreader import AttributesImpl

# the native package uses utf and windows line boundaries for standalone xml
KStandaloneXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'

# shared namespace roots keep emitted property names and relationship types coherent
KPackageNs = "http://schemas.openxmlformats.org/package/2006"

# office properties share the package s independent document namespace root
KOfficeNs = "http://schemas.openxmlformats.org/officeDocument/2006"

# property scalars declare the native variant namespace beside their owning root
KVariantNs = KOfficeNs + "/docPropsVTypes"


# a parsed property model must regenerate text and attribute escaping from its own typed nodes
def WriteXmlNode(Writer: XMLGenerator, NodeValue: Element) -> None:
    Writer.startElement(NodeValue.tag, AttributesImpl(NodeValue.attrib))
    if NodeValue.text is not None:
        Writer.characters(NodeValue.text)
    for Child in NodeValue:
        WriteXmlNode(Writer, Child)
    Writer.endElement(NodeValue.tag)


# metadata dialects choose only the known declaration and empty element framing
def EmitNativeXml(
    RootValue: Element, *, Standalone: bool = True, CompactTags: bool = True
) -> bytes:
    Stream = BytesIO()
    Declaration = KStandaloneXml if Standalone else '<?xml version="1.0"?>'
    _ = Stream.write(Declaration.encode("ascii") + b"\r\n")
    Writer = XMLGenerator(Stream, encoding="utf-8", short_empty_elements=CompactTags)
    WriteXmlNode(Writer, RootValue)
    Writer.endDocument()
    return Stream.getvalue() + b"\r\n"
