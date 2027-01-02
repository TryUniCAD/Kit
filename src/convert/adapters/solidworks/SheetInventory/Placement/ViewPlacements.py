from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.ViewPosition import (
    ViewPosition,
)
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory


# the display stream and the sheet inventory each retain their own order even for identical centres
@DataClass(frozen=True, slots=True)
class ViewPlacements:
    Inventory: SheetInventory
    Positions: tuple[ViewPosition, ...]
    SoleOwner: LinkedView | None
