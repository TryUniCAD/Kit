from convert.adapters.solidworks.Container.Format import KDisplayListsStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import OpenInventory
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.ReadPositions import (
    ReadPositions,
)
from convert.adapters.solidworks.SheetInventory.Placement.ViewPlacements import (
    ViewPlacements,
)


# display records have no proven view key so only a unique inventory owner can receive a placement
def InspectViews(Payload: bytes) -> ViewPlacements:
    Archive, Inventory = OpenInventory(Payload)
    Count = sum(len(Sheet.Views) for Sheet in Inventory.Sheets)
    Display = Archive.GetAction(KDisplayListsStream)
    if Display is None:
        if Count:
            raise ValueError("drawing views require a display list")
        return ViewPlacements(Inventory, (), None)
    Positions = ReadPositions(Display, Count)
    Owner = None
    if Count == 1:
        (Populated,) = (Sheet for Sheet in Inventory.Sheets if Sheet.Views)
        Owner = LinkedView(Populated.SheetId, Populated.NameValue, Populated.Views[0])
    return ViewPlacements(Inventory, Positions, Owner)
