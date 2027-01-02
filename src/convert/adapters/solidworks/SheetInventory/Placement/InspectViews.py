from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KDisplayListsStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import OpenInventory
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.ReadPositions import (
    ReadPositions,
)
from convert.adapters.solidworks.SheetInventory.Placement.ViewPlacements import (
    ViewPlacements,
)


# placement inspection does not require the definition transform used for projection
def InspectViews(Payload: bytes) -> ViewPlacements:
    return OpenPlacements(Payload)[1]


# display records have no proven view key so only a unique inventory owner can receive a placement
def OpenPlacements(Payload: bytes) -> tuple[SldprtArchive, ViewPlacements]:
    Archive, Inventory = OpenInventory(Payload)
    Count = sum(len(Sheet.Views) for Sheet in Inventory.Sheets)
    Display = Archive.GetAction(KDisplayListsStream)
    if Display is None:
        if Count:
            raise ValueError("drawing views require a display list")
        return Archive, ViewPlacements(Inventory, (), None)
    Positions = ReadPositions(Display, Count)
    Owner = None
    if Count == 1:
        (Populated,) = (Sheet for Sheet in Inventory.Sheets if Sheet.Views)
        Owner = LinkedView(Populated.SheetId, Populated.NameValue, Populated.Views[0])
    return Archive, ViewPlacements(Inventory, Positions, Owner)
