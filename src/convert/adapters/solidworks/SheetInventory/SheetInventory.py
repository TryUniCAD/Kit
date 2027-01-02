from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.SavedSheet import SavedSheet


# inspection must bind the saved sheet data to its source without granting document conversion
@DataClass(frozen=True, slots=True)
class SheetInventory:
    SourceDigest: str
    CurrentSheet: str
    Sheets: tuple[SavedSheet, ...]
