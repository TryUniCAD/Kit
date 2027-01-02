from convert.adapters.solidworks.Container.Format import KDisplayListsStream
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import OpenInventory
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.PositionedView import (
    PositionedView,
)
from convert.adapters.solidworks.SheetInventory.Placement.ReadPositions import (
    ReadPositions,
)
from convert.adapters.solidworks.SheetInventory.Placement.ViewPlacements import (
    ViewPlacements,
)
from convert.adapters.solidworks.SheetInventory.SheetProps import ReadSheetProps
from convert.adapters.solidworks.SheetInventory.SheetXml import ReadSheetXml
from convert.adapters.solidworks.SheetInventory.ViewIndex import ReadViewIndex


# display pairs follow the configuration index even when the keyword sheets appear in reverse order
def InspectViews(Payload: bytes) -> ViewPlacements:
    Archive, Inventory = OpenInventory(Payload)
    Information = ReadSheetXml(Archive.Require(KInformationStream), Keywords=False)
    Props = ReadSheetProps(Information)
    Index = ReadViewIndex(Props["SW-Config-Model-View-Sheet-List"])
    Owners = {
        (Sheet.NameValue, ModelView.NameValue): LinkedView(
            Sheet.SheetId, Sheet.NameValue, ModelView
        )
        for Sheet in Inventory.Sheets
        for ModelView in Sheet.Views
    }
    if Index.keys() != Owners.keys():
        raise ValueError("drawing view index disagrees with saved sheet owners")
    Display = Archive.GetAction(KDisplayListsStream)
    if Display is None:
        if Index:
            raise ValueError("drawing views require a display list")
        return ViewPlacements(Inventory, ())
    Positions = ReadPositions(Display, len(Index))
    return ViewPlacements(
        Inventory,
        tuple(
            PositionedView(Owners[KeyValue], Position)
            for KeyValue, Position in zip(Index, Positions, strict=True)
        ),
    )
