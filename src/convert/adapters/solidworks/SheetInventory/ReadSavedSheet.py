from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.SheetInventory.PaperRows import KPaperRow, ReadPositive
from convert.adapters.solidworks.SheetInventory.SavedSheet import SavedSheet
from convert.adapters.solidworks.SheetInventory.SheetView import ReadSheetView


# the paper row and the keyword scale must identify the same sheet without fallback defaults
def ReadSavedSheet(
    Entry: Element,
    Papers: dict[str, KPaperRow],
    References: dict[tuple[str, str], tuple[str, int, str]],
) -> SavedSheet:
    SheetName = Entry.get("Name", "")
    SheetId = ReadPropId(Entry.get("id"))
    Paper = Papers.get(SheetName)
    if SheetId < 1 or Paper is None:
        raise ValueError("drawing sheet has no matching identifier or paper row")
    (PaperSize,) = Entry.findall("PaperSize")
    (Numerator,) = Entry.findall("ScaleNumerator")
    (Denominator,) = Entry.findall("ScaleDenominator")
    PaperCode = PaperSize.get("Description", "")
    if len(PaperSize) or len(Numerator) or len(Denominator) or not PaperCode.strip():
        raise ValueError("drawing sheet has incomplete paper or scale data")
    Scale = ReadPositive(Numerator.text or ""), ReadPositive(Denominator.text or "")
    Width, Height, ScaleTop, ScaleBase, FormatPath = Paper
    if Scale != (ScaleTop, ScaleBase):
        raise ValueError("drawing sheet scale disagrees with its paper row")
    InnerIds = Entry.findall("id")
    if InnerIds and (len(InnerIds) != 1 or InnerIds[0].text != str(SheetId)):
        raise ValueError("drawing sheet identifier mismatch")
    Views = tuple(
        ReadSheetView(Child, SheetName, References) for Child in Entry.findall("View")
    )
    return SavedSheet(
        SheetId,
        SheetName,
        PaperCode,
        float(Width),
        float(Height),
        float(ScaleTop),
        float(ScaleBase),
        Views,
        FormatPath,
    )
