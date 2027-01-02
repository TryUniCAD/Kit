from hashlib import sha256 as HashBytes

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.SheetInventory.InspectLinks import InspectLinks
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing
from tests.Convert.Solidworks.Drawing.LinkInputs import KIndexedModel, LinkDrawing
from tests.Convert.Solidworks.Drawing.MakeModelHead import MakeModelHead


# one directory entry must retain both sheet owners and the original spelling of each reference
@TestMark.parametrize("ModelPath", (KIndexedModel, "c:/MODELS/poly5a.sldprt"))
def TestSharedPart(ModelPath: str) -> None:
    Payload = LinkDrawing(MakeModelHead(ModelPath=ModelPath))
    Report = InspectLinks(Payload)
    assert Report.Inventory == InspectSheets(Payload)
    assert Report.Inventory.SourceDigest == HashBytes(Payload).hexdigest()
    (Model,) = Report.Parts
    assert (Model.PathValue, Model.NameValue) == (ModelPath, "poly5a")
    assert tuple(
        (Entry.SheetId, Entry.SheetName, Entry.View.NameValue) for Entry in Model.Views
    ) == ((14, "Sheet2", "Drawing View2"), (4, "Sheet1", "Drawing View1"))
    assert tuple(Entry.View for Entry in Model.Views) == tuple(
        Sheet.Views[0] for Sheet in Report.Inventory.Sheets
    )
    for Entry in Model.Views:
        assert Entry.View.ModelPath == "poly5a.sldprt"
        assert Entry.View.IndexedPath == KIndexedModel


# two parts with identical filenames must follow directory order even when sheet order runs backwards
def TestSplitLinks() -> None:
    OtherPath = r"C:\Archive\poly5a.SLDPRT"
    Payload = LinkDrawing(MakeModelHead(OtherPath=OtherPath), OtherPath)
    Report = InspectLinks(Payload)
    assert tuple(Model.PathValue for Model in Report.Parts) == (
        KIndexedModel,
        OtherPath,
    )
    assert tuple(Sheet.SheetId for Sheet in Report.Inventory.Sheets) == (14, 4)
    for Model, Sheet in zip(
        Report.Parts, reversed(Report.Inventory.Sheets), strict=True
    ):
        (Entry,) = Model.Views
        assert (Entry.SheetId, Entry.SheetName) == (Sheet.SheetId, Sheet.NameValue)
        assert Model.NameValue == "poly5a" and Entry.View.IndexedPath == Model.PathValue
        assert (Entry.View,) == Sheet.Views


# sheet inspection remains available when the optional directory is missing or structurally damaged
def TestHeaderLinks() -> None:
    Header = MakeModelHead()
    for Payload in (
        ReadDrawing("multisheet"),
        LinkDrawing(Header[:-1]),
        LinkDrawing(Header + b"\x00"),
    ):
        assert len(InspectSheets(Payload).Sheets) == 2
        with ExpectError(ValueError):
            _ = InspectLinks(Payload)


# a valid short filename cannot repair a conflicting identity or an incomplete directory
def TestBadLinks() -> None:
    for Header in (
        MakeModelHead(SelfKind=2),
        MakeModelHead(FileKind=3),
        MakeModelHead(ModelName="other"),
        MakeModelHead(ConfigName="Default"),
        MakeModelHead(Copies=0),
        MakeModelHead(Copies=2),
        MakeModelHead(OtherPath="c:/MODELS/poly5a.sldprt"),
        MakeModelHead(OtherPath=r"C:\Models\unused.SLDPRT"),
        MakeModelHead(ModelPath=r"C:\Archive\poly5a.SLDPRT"),
    ):
        Payload = LinkDrawing(Header)
        with ExpectError(ValueError):
            _ = InspectLinks(Payload)


# even an exact match between the directory and sheet index cannot legitimize an ambiguous path
@TestMark.parametrize(
    "Invalid",
    ("poly5a.SLDPRT", r"C:Models\poly5a.SLDPRT", r"C:\Other\..\Archive\poly5a.SLDPRT"),
)
def TestLoosePath(Invalid: str) -> None:
    Header = MakeModelHead(OtherPath=Invalid)
    Payload = LinkDrawing(Header, Invalid)
    assert InspectSheets(Payload).Sheets[0].Views[0].IndexedPath == Invalid
    with ExpectError(ValueError):
        _ = InspectLinks(Payload)


# unicode case folding would conflate two separately spelled directories beyond the supported ascii aliases
def TestLinkCase() -> None:
    Header = MakeModelHead(OtherPath=r"C:\Étage\poly5a.SLDPRT")
    Payload = LinkDrawing(Header, r"C:\étage\poly5a.SLDPRT")
    assert len(InspectSheets(Payload).Sheets) == 2
    with ExpectError(ValueError):
        _ = InspectLinks(Payload)
