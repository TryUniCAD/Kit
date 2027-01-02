from pytest import mark as TestMark

from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import KDrawingPins, ReadDrawing


# the saved view order and the sheet scale remain independent of model reuse and custom view scales
@TestMark.parametrize(
    ("CaseName", "ModelPath", "ViewOrder"),
    (
        ("angled", "poly5b.sldprt", (2, 3, 1)),
        ("large", "poly5a.sldprt", (1,)),
        ("minimal", "poly5deep.sldprt", (2, 1)),
        ("orient-front", "poly5a.sldprt", (1,)),
        ("orient-iso", "poly5a.sldprt", (1,)),
        ("orient-right", "poly5a.sldprt", (1,)),
        ("orient-top", "poly5a.sldprt", (1,)),
        ("projected", "poly5a.sldprt", (1, 2)),
        ("scale3", "poly5a.sldprt", (1,)),
        ("standard", "poly5a.sldprt", (1, 2, 3, 4)),
    ),
)
def TestModelViews(CaseName: str, ModelPath: str, ViewOrder: tuple[int, ...]) -> None:
    Report = InspectSheets(ReadDrawing(CaseName))
    assert Report.SourceDigest == KDrawingPins[CaseName]
    (Sheet,) = Report.Sheets
    assert Report.CurrentSheet == Sheet.NameValue
    assert (Sheet.SheetId, Sheet.NameValue) == (4, "Sheet1")
    assert Sheet.PaperSize == ("12" if CaseName == "large" else "0")
    assert (Sheet.WidthMetres, Sheet.HeightMetres) == (0.2794, 0.2159)
    assert Sheet.ScaleNumerator == (1.0 if CaseName == "angled" else 2.0)
    assert Sheet.ScaleDenominator == 1.0
    assert all(Entry.ConfigId == 0 for Entry in Sheet.Views)
    assert tuple(
        (Entry.NameValue, Entry.ModelPath, Entry.Description) for Entry in Sheet.Views
    ) == tuple((f"Drawing View{Index}", ModelPath, "Default") for Index in ViewOrder)


# keyword order differs from sheet index order and a format entry between the sheets owns no view
@TestMark.parametrize("CaseName", ("multisheet", "coincident"))
def TestSheetOwners(CaseName: str) -> None:
    Report = InspectSheets(ReadDrawing(CaseName))
    assert Report.SourceDigest == KDrawingPins[CaseName]
    assert tuple(
        (Sheet.SheetId, Sheet.NameValue, Sheet.PaperSize) for Sheet in Report.Sheets
    ) == ((14, "Sheet2", "12"), (4, "Sheet1", "0"))
    assert Report.CurrentSheet == "Sheet2"
    for Sheet, ViewName in zip(
        Report.Sheets, ("Drawing View2", "Drawing View1"), strict=True
    ):
        assert (Sheet.WidthMetres, Sheet.HeightMetres) == (0.2794, 0.2159)
        assert (Sheet.ScaleNumerator, Sheet.ScaleDenominator) == (2.0, 1.0)
        (ModelView,) = Sheet.Views
        assert ModelView.NameValue == ViewName
        assert ModelView.ModelPath == "poly5a.sldprt"
        assert ModelView.Description == "Default"
        assert ModelView.ConfigId == 0
        assert ModelView.IndexedPath == r"C:\Models\poly5a.SLDPRT"
