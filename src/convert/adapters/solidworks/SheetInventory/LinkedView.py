from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.SavedView import SavedView


# the same part can have different configurations and view names on each sheet
@DataClass(frozen=True, slots=True)
class LinkedView:
    SheetId: int
    SheetName: str
    View: SavedView
