from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView


# retain the native directory spelling independently of the indexed path on each view
@DataClass(frozen=True, slots=True)
class SavedPart:
    PathValue: str
    NameValue: str
    Views: tuple[LinkedView, ...]
