from copy import deepcopy as DeepCopy
from dataclasses import replace as ReplaceValue
from xml.etree.ElementTree import SubElement

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectLinks import InspectLinks
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import KDrawingPins, ReadDrawing
from tests.Convert.Solidworks.Drawing.LinkInputs import LinkDrawing
from tests.Convert.Solidworks.Drawing.MakeModelHead import MakeModelHead


# reduced controls must retain each saved paper caption without inventing the omitted sheet properties
@TestMark.parametrize("CaseName", tuple(KDrawingPins))
def TestSheetProps(CaseName: str) -> None:
    Payload = ReadDrawing(CaseName)
    Keywords = ParseXml(SldprtArchive.from_bytes(Payload).streams[KeywordsStream])
    Sheets = InspectSheets(Payload).Sheets
    Expected = (
        (("Sheet2", 2), ("Sheet1", 1))
        if CaseName in ("multisheet", "coincident")
        else (("Sheet1", 1),)
    )
    assert tuple((Sheet.NameValue, Sheet.NameIndex) for Sheet in Sheets) == Expected
    Entries = Keywords.findall("Sheet[@Type='Sheet']")
    for Sheet, Entry in zip(Sheets, Entries, strict=True):
        (Paper,) = Entry.findall("PaperSize")
        assert Sheet.PaperLabel == (Paper.text or "")
        assert Sheet.CustomPropertyView is None and Sheet.TemplateName is None


# changing the name index alone must preserve the current sheet and the keyword order
def TestIndexSwap() -> None:
    Payload = ReadDrawing("multisheet")
    Baseline = InspectSheets(Payload)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Information = ParseXml(Streams[KInformationStream])
    for Label, Before, After in (
        ("SW-All Sheet Names", "Sheet1@Sheet2@", "Sheet2@Sheet1@"),
        ("SW-Current Sheet", "2", "1"),
    ):
        (Entry,) = Information.findall(f"propertySection/property[@name='{Label}']")
        (Field,) = Entry
        assert Field.text == Before
        setattr(Field, "text", After)
    Streams[KInformationStream] = EncodeNativeXml(Information)
    Report = InspectSheets(BuildSldprt(Streams, Template=Payload))
    assert Report.CurrentSheet == Baseline.CurrentSheet == "Sheet2"
    assert Report.Sheets == tuple(
        ReplaceValue(Sheet, NameIndex=Index)
        for Index, Sheet in enumerate(Baseline.Sheets, start=1)
    )


# literal captions and empty values must remain separate from configurations and external format paths
def TestSavedTexts() -> None:
    Payload = LinkDrawing(MakeModelHead())
    Baseline = InspectLinks(Payload)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    Current, Earlier = Keywords.findall("Sheet[@Type='Sheet']")
    (Format,) = Keywords.findall("Sheet[@Type='Sheet Format']")
    Caption = "  β & profile  "
    Template = r"  Z:\Drafts\..\frame.drt  "
    PaperText = "  A & B  "
    for TagName, Value in (("CustomPropertyView", Caption), ("TemplateName", Template)):
        setattr(SubElement(Current, TagName), "text", Value)
        _ = SubElement(Earlier, TagName)
        setattr(SubElement(Format, TagName), "text", "format only")
    for Entry, Label in ((Current, PaperText), (Earlier, "")):
        (Paper,) = Entry.findall("PaperSize")
        setattr(Paper, "text", Label)
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Changed = BuildSldprt(Streams, Template=Payload)
    Result = InspectLinks(Changed)
    assert Result.Inventory == InspectSheets(Changed)
    assert Result.Parts == Baseline.Parts
    First, Other = Baseline.Inventory.Sheets
    assert First.FormatPath and First.FormatPath != Template
    assert Result.Inventory.Sheets == (
        ReplaceValue(
            First,
            CustomPropertyView=Caption,
            TemplateName=Template,
            PaperLabel=PaperText,
        ),
        ReplaceValue(Other, CustomPropertyView="", TemplateName="", PaperLabel=""),
    )


# competing or structured values must not silently disappear from either drawing inspection route
@TestMark.parametrize("TagName", ("CustomPropertyView", "TemplateName", "PaperSize"))
@TestMark.parametrize("Damage", ("repeated", "nested", "structured"))
def TestSheetDamage(TagName: str, Damage: str) -> None:
    Payload = LinkDrawing(MakeModelHead())
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    Current, _ = Keywords.findall("Sheet[@Type='Sheet']")
    if TagName == "PaperSize":
        (Field,) = Current.findall(TagName)
    else:
        Field = SubElement(Current, TagName)
        setattr(Field, "text", "saved")
    if Damage == "repeated":
        Current.append(DeepCopy(Field))
    elif Damage == "nested":
        if TagName != "PaperSize":
            Current.remove(Field)
        SubElement(Current, "Group").append(DeepCopy(Field))
    else:
        _ = SubElement(Field, "Child")
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)
    with ExpectError(ValueError):
        _ = InspectLinks(Changed)
