from copy import deepcopy as DeepCopy

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# the saved format and view indexes independently constrain dimensions scale and model references for both sheets
@TestMark.parametrize(
    ("PropertyName", "Before", "After"),
    (
        ("SW-Total Sheets", "2", "1"),
        ("SW-Current Sheet", "2", "1"),
        ("SW-Sheet Name", "Sheet2", "Sheet1"),
        ("SW-All Sheet Names", "Sheet2@", "Other@"),
        ("SW-All Sheet Format Data", "Sheet1@", "Missing@"),
        ("SW-All Sheet Format Data", "Sheet2@", "Sheet1@"),
        ("SW-All Sheet Format Data", "0.279400", "NaN"),
        ("SW-All Sheet Format Data", "0.215900", "0"),
        ("SW-All Sheet Format Data", "2.000000@1.000000", "3@1"),
        ("SW-All Sheet Format Data", "2.000000@1.000000", "2@Inf"),
        ("SW-All Sheet Format Data", "2.000000@1.000000", "2.0000000000000001@1"),
        ("SW-All Sheet Format Data", "2.000000@1.000000", "2@1.0000000000000001"),
        ("SW-All Sheet Format Data", ".slddrt@0.000000@", ".slddrt@"),
        ("SW-Config-Model-View-Sheet-List", "Drawing View1@", "Other@"),
        ("SW-Config-Model-View-Sheet-List", "View1@Sheet1", "View1@Sheet2"),
        ("SW-Config-Model-View-Sheet-List", "poly5a.SLDPRT", "other.SLDPRT"),
    ),
)
def TestSavedIndex(PropertyName: str, Before: str, After: str) -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    RootValue = ParseXml(Streams[KInformationStream])
    (Property,) = (
        Entry
        for Entry in RootValue.iter("property")
        if Entry.get("name") == PropertyName
    )
    (Field,) = Property
    assert Field.text is not None and Before in Field.text
    setattr(Field, "text", Field.text.replace(Before, After, 1))
    Streams[KInformationStream] = EncodeNativeXml(RootValue)
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)


# an unrelated dictionary name cannot share a selected property identifier or claim another spelling of its name
@TestMark.parametrize("Alias", ("identifier", "name"))
def TestSheetAlias(Alias: str) -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    RootValue = ParseXml(Streams[KInformationStream])
    (Section,) = RootValue.findall("propertySection")
    (Record,) = Section.findall("propertyNameDictionaryElement[@name='SW-Sheet Name']")
    Extra = DeepCopy(Record)
    if Alias == "identifier":
        Extra.set("name", "Other Label")
    else:
        Extra.set("name", "sw-sheet name")
        Highest = max(int(Entry.attrib["pid"]) for Entry in Section.findall("property"))
        Extra.set("pid", str(Highest + 1))
    Section.append(Extra)
    Streams[KInformationStream] = EncodeNativeXml(RootValue)
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)
