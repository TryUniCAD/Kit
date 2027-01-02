from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.SheetInventory.PaperRows import KPaperRow, ReadPositive
from convert.adapters.solidworks.SheetInventory.SavedSheet import SavedSheet
from convert.adapters.solidworks.SheetInventory.SheetView import ReadSheetView


# a missing keyword and an explicitly empty caption carry different saved state
def SheetText(Entry: Element, Label: str) -> str | None:
    Children = Entry.findall(Label)
    if len(Children) > 1 or len(Children) != len(Entry.findall(f".//{Label}")):
        raise ValueError(f"drawing sheet has ambiguous {Label} ownership")
    if not Children:
        return None
    (FieldValue,) = Children
    if len(FieldValue):
        raise ValueError(f"drawing sheet requires plain {Label} text")
    return FieldValue.text or ""


# the paper row and the keyword scale must identify the same sheet without fallback defaults
def ReadSavedSheet(
    Entry: Element,
    Papers: dict[str, KPaperRow],
    References: dict[tuple[str, str], tuple[str, int, str]],
    Positions: dict[str, int],
) -> SavedSheet:
    SheetName = Entry.get("Name", "")
    SheetId = ReadPropId(Entry.get("id"))
    Paper = Papers.get(SheetName)
    if SheetId < 1 or Paper is None:
        raise ValueError("drawing sheet has no matching identifier or paper row")
    PaperLabel = SheetText(Entry, "PaperSize")
    if PaperLabel is None:
        raise ValueError("drawing sheet has no paper size")
    (PaperSize,) = Entry.findall("PaperSize")
    (Numerator,) = Entry.findall("ScaleNumerator")
    (Denominator,) = Entry.findall("ScaleDenominator")
    PaperCode = PaperSize.get("Description", "")
    if len(Numerator) or len(Denominator) or not PaperCode.strip():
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
        NameIndex=Positions[SheetName],
        CustomPropertyView=SheetText(Entry, "CustomPropertyView"),
        TemplateName=SheetText(Entry, "TemplateName"),
        PaperLabel=PaperLabel,
    )
