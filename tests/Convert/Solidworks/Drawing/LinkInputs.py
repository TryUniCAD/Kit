from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing

# both saved views start with this indexed identity regardless of their short keyword spelling
KIndexedModel = r"C:\Models\poly5a.SLDPRT"


# vary one sheet by owner name because the independent saved indexes use different ordering
def LinkDrawing(Header: bytes, SecondPath: str | None = None) -> bytes:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Streams["Header2"] = Header
    if SecondPath is not None:
        Information = ParseXml(Streams[KInformationStream])
        (Property,) = Information.findall(
            "propertySection/property[@name='SW-Config-Model-View-Sheet-List']"
        )
        (Field,) = Property
        Owner = "@Drawing View2@Sheet2"
        Before = KIndexedModel + Owner
        assert Field.text is not None and Field.text.count(Before) == 1
        setattr(Field, "text", Field.text.replace(Before, SecondPath + Owner))
        Streams[KInformationStream] = EncodeNativeXml(Information)
    return BuildSldprt(Streams, Template=Payload)
