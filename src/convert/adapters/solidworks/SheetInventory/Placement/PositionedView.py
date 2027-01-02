from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.ViewPosition import (
    ViewPosition,
)


# distinct views can have coincident centres even when they reference the same model
@DataClass(frozen=True, slots=True)
class PositionedView:
    Owner: LinkedView
    Position: ViewPosition
