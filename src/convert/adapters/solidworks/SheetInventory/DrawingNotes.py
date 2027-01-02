from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory


# keyword text is document scoped and does not establish a graphical attachment to a particular sheet
@DataClass(frozen=True, slots=True)
class DrawingNotes:
    Inventory: SheetInventory
    Notes: tuple[str, ...]
