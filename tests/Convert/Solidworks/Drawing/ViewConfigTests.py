from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# independent edits to the three saved references distinguish ownership conflicts from malformed identifiers
def RepackView(SheetConfig: str, GlobalConfig: str, ListedConfig: str) -> bytes:
    Payload = ReadDrawing("orient-front")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    (LocalView,) = Keywords.findall("Sheet[@Type='Sheet']/View")
    (GlobalView,) = Keywords.findall("View")
    assert LocalView.attrib["id"] == GlobalView.attrib["id"] == "0"
    LocalView.set("id", SheetConfig)
    GlobalView.set("id", GlobalConfig)
    Information = ParseXml(Streams[KInformationStream])
    (Property,) = Information.findall(
        "propertySection/property[@name='SW-Config-Model-View-Sheet-List']"
    )
    (Field,) = Property
    assert Field.text is not None
    Fields = Field.text.split("@")
    assert Fields[:4] == ["1:", "", "Default", "0"]
    Fields[3] = ListedConfig
    setattr(Field, "text", "@".join(Fields))
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Streams[KInformationStream] = EncodeNativeXml(Information)
    return BuildSldprt(Streams, Template=Payload)


# a consistent nonzero selection must survive even though every unmodified drawing uses configuration zero
def TestViewConfig() -> None:
    Report = InspectSheets(RepackView("17", "17", "17"))
    (Sheet,) = Report.Sheets
    (ModelView,) = Sheet.Views
    assert type(ModelView.ConfigId) is int and ModelView.ConfigId == 17
    assert ModelView.Description == "Default" and ModelView.NameValue == "Drawing View1"


# each index must agree with the other two even when model and configuration names still match
@TestMark.parametrize(
    ("SheetConfig", "GlobalConfig", "ListedConfig"),
    (("17", "0", "0"), ("0", "17", "0"), ("0", "0", "17")),
)
def TestViewIdClash(SheetConfig: str, GlobalConfig: str, ListedConfig: str) -> None:
    Payload = RepackView(SheetConfig, GlobalConfig, ListedConfig)
    with ExpectError(ValueError):
        _ = InspectSheets(Payload)


# matching copies cannot legitimize a negative missing or noncanonical configuration identifier
@TestMark.parametrize("Invalid", ("-1", "", "01", "+1", "unknown"))
def TestBadViewId(Invalid: str) -> None:
    Payload = RepackView(Invalid, Invalid, Invalid)
    with ExpectError(ValueError):
        _ = InspectSheets(Payload)
