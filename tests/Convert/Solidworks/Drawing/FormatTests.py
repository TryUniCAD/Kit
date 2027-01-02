from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# an external reference belongs to its named sheet even when the keyword sequence reverses the paper rows
@TestMark.parametrize(
    ("Replacement", "Accepted"),
    (
        (None, True),
        (r"Z:\Drafts\α & β\..\Frame.SlDdRt", True),
        (r"Z:\Drafts\Frame.slddrt.bak", False),
        (r"Z:\Drafts\Frame.sldprt", False),
        (r"Z:\Drafts\Frame@Other.slddrt", False),
        ("", False),
    ),
)
def TestFormatPath(Replacement: str | None, Accepted: bool) -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Information = ParseXml(Streams[KInformationStream])
    (Property,) = Information.findall(
        "propertySection/property[@name='SW-All Sheet Format Data']"
    )
    (Field,) = Property
    TextValue = Field.text
    assert TextValue is not None
    (Extended,) = (
        Record.split("@")
        for Record in TextValue.split("@@")
        if Record.startswith("Sheet2@")
    )
    assert len(Extended) == 10 and Extended[7].casefold().endswith(".slddrt")
    if Replacement is not None:
        setattr(Field, "text", TextValue.replace(Extended[7], Replacement, 1))
        Streams[KInformationStream] = EncodeNativeXml(Information)
        Payload = BuildSldprt(Streams)
    if not Accepted:
        with ExpectError(ValueError):
            _ = InspectSheets(Payload)
        return
    Current, Earlier = InspectSheets(Payload).Sheets
    assert Current.NameValue == "Sheet2" and Earlier.NameValue == "Sheet1"
    assert Current.FormatPath == (Extended[7] if Replacement is None else Replacement)
    assert Earlier.FormatPath is None
