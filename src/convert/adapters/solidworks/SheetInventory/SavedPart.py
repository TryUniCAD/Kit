from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView


# retain the native directory spelling independently of each view's indexed model path
@DataClass(frozen=True, slots=True)
class SavedPart:
    PathValue: str
    NameValue: str
    Views: tuple[LinkedView, ...]
