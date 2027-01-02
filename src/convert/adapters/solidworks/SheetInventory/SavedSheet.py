from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.SavedView import SavedView


# each view needs its own sheet context even when multiple sheets cite the same model
@DataClass(frozen=True, slots=True)
class SavedSheet:
    SheetId: int
    NameValue: str
    PaperSize: str
    WidthMetres: float
    HeightMetres: float
    ScaleNumerator: float
    ScaleDenominator: float
    Views: tuple[SavedView, ...]
    FormatPath: str | None = None
    NameIndex: int | None = None
    CustomPropertyView: str | None = None
    TemplateName: str | None = None
    PaperLabel: str = ""
