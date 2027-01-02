from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.Placement.PositionedView import (
    PositionedView,
)
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory


# the saved view index can interleave sheets while the inventory preserves keyword order
@DataClass(frozen=True, slots=True)
class ViewPlacements:
    Inventory: SheetInventory
    Views: tuple[PositionedView, ...]
