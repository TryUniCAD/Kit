from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.SavedPart import SavedPart
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory


# only a directory checked against the full inventory can establish the saved owners of a model
@DataClass(frozen=True, slots=True)
class DrawingLinks:
    Inventory: SheetInventory
    Parts: tuple[SavedPart, ...]
