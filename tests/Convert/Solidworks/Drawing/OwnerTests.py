from copy import deepcopy as DeepCopy

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# template entries must never mask invalid real sheet identities or detached view records
@TestMark.parametrize(
    "Contrast",
    ("duplicate", "zero", "name", "unknown", "orphan", "repeated", "model", "scale"),
)
def TestSheetOwner(Contrast: str) -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    RootValue = ParseXml(Streams[KeywordsStream])
    First, Other = RootValue.findall(".//{*}Sheet[@Type='Sheet']")
    (ModelView,) = First.findall("{*}View")
    if Contrast in ("duplicate", "zero"):
        First.set("id", Other.attrib["id"] if Contrast == "duplicate" else "0")
    elif Contrast in ("name", "unknown"):
        First.set("Name", Other.attrib["Name"] if Contrast == "name" else "Other")
    elif Contrast == "orphan":
        First.remove(ModelView)
        RootValue.append(ModelView)
    elif Contrast == "repeated":
        First.append(DeepCopy(ModelView))
    elif Contrast == "model":
        setattr(ModelView, "text", "other.sldprt")
    else:
        (Scale,) = First.findall("{*}ScaleDenominator")
        setattr(Scale, "text", "NaN")
    Streams[KeywordsStream] = EncodeNativeXml(RootValue)
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)


# a wrapped record must not disappear behind complete direct indexes that still agree on the original sheet
@TestMark.parametrize("Hidden", ("sheet", "sheet view", "document view"))
def TestWrappedRows(Hidden: str) -> None:
    Payload = ReadDrawing("orient-front")
    Streams = SldprtArchive.from_bytes(Payload).streams
    RootValue = ParseXml(Streams[KeywordsStream])
    (Sheet,) = RootValue.findall("Sheet[@Type='Sheet']")
    (ModelView,) = Sheet.findall("View")
    Parent = Sheet if Hidden == "sheet view" else RootValue
    Wrapper = Parent.makeelement("Group", {})
    if Hidden == "sheet":
        Extra = DeepCopy(Sheet)
        (Child,) = Extra.findall("View")
        Extra.remove(Child)
        Wrapper.append(Extra)
    else:
        Wrapper.append(DeepCopy(ModelView))
    Parent.append(Wrapper)
    Streams[KeywordsStream] = EncodeNativeXml(RootValue)
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)
