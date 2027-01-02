from dataclasses import replace as ReplaceValue
from hashlib import sha256 as HashBytes
from xml.etree.ElementTree import SubElement

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.SheetInventory.InspectNotes import InspectNotes
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import KDrawingPins, ReadDrawing


# the reduced controls omit notes so the reader must not infer text from titles or model references
@TestMark.parametrize("CaseName", tuple(KDrawingPins))
def TestNoNotes(CaseName: str) -> None:
    Payload = ReadDrawing(CaseName)
    Keywords = ParseXml(SldprtArchive.from_bytes(Payload).streams[KeywordsStream])
    assert not Keywords.findall(".//Note")
    Report = InspectNotes(Payload)
    assert Report.Inventory == InspectSheets(Payload)
    assert Report.Notes == ()


# independent keyword edits distinguish empty records and repeated captions from a missing note
@TestMark.parametrize(
    ("CaseName", "Texts"),
    (
        ("standard", ("Kit five-line pad / standard views",)),
        ("minimal", ("Kit five-line pad / 17 mm",)),
        ("angled", ("Kit five-line pad / shifted profile",)),
        ("multisheet", ("multi sheet note",)),
        ("large", ("",)),
        (
            "coincident",
            (" β & <plate>  ", "", "\t \n", " β & <plate>  ", '$PRP:"Title"'),
        ),
    ),
)
def TestNoteText(CaseName: str, Texts: tuple[str, ...]) -> None:
    Payload = ReadDrawing(CaseName)
    Baseline = InspectSheets(Payload)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    for Value in Texts:
        setattr(SubElement(Keywords, "Note"), "text", Value)
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Updated = BuildSldprt(Streams, Template=Payload)
    Report = InspectNotes(Updated)
    Digest = HashBytes(Updated).hexdigest()
    assert Digest != Baseline.SourceDigest
    assert Report.Inventory == InspectSheets(Updated)
    assert Report.Inventory == ReplaceValue(Baseline, SourceDigest=Digest)
    assert Report.Notes == Texts


# valid surrounding notes must not hide an unsupported caption or let a sheet claim document text
@TestMark.parametrize(
    "Damage",
    ("sheet", "format", "wrapped", "structured", "attributed", "namespaced", "alias"),
)
def TestNoteOwners(Damage: str) -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    setattr(SubElement(Keywords, "Note"), "text", "first")
    Parent = Keywords
    if Damage == "sheet":
        Parent = Keywords.findall("Sheet[@Type='Sheet']")[0]
    elif Damage == "format":
        (Parent,) = Keywords.findall("Sheet[@Type='Sheet Format']")
    elif Damage == "wrapped":
        Parent = SubElement(Keywords, "Group")
    Labels = {"namespaced": "{urn:contrast}Note", "alias": "nOtE"}
    Entry = SubElement(Parent, Labels.get(Damage, "Note"))
    setattr(Entry, "text", "ambiguous")
    if Damage == "attributed":
        Entry.set("id", "7")
    elif Damage == "structured":
        setattr(SubElement(Entry, "Span"), "text", "fragment")
    setattr(SubElement(Keywords, "Note"), "text", "last")
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Updated = BuildSldprt(Streams, Template=Payload)
    assert InspectSheets(Updated).Sheets == InspectSheets(Payload).Sheets
    with ExpectError(ValueError):
        _ = InspectNotes(Updated)


# readable note strings cannot establish drawing identity or repair an inconsistent inventory
@TestMark.parametrize("Damage", ("root", "sheet"))
def TestNoteSource(Damage: str) -> None:
    Payload = ReadDrawing("standard")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Keywords = ParseXml(Streams[KeywordsStream])
    setattr(SubElement(Keywords, "Note"), "text", "valid text")
    if Damage == "root":
        del Streams["Contents/Definition"]
    else:
        (Sheet,) = Keywords.findall("Sheet[@Type='Sheet']")
        Sheet.set("Name", "unlisted")
    Streams[KeywordsStream] = EncodeNativeXml(Keywords)
    Updated = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectNotes(Updated)
