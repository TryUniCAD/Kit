from convert.adapters.solidworks.SheetInventory.Orientation.OrientedView import (
    OrientedView,
)
from convert.adapters.solidworks.SheetInventory.Orientation.ReadTransform import (
    ReadTransform,
)
from convert.adapters.solidworks.SheetInventory.Placement.InspectViews import (
    OpenPlacements,
)


# a rotation cannot resolve which of several unnamed display pairs belongs to a model view
def InspectRotation(Payload: bytes) -> OrientedView:
    Archive, Report = OpenPlacements(Payload)
    Owner = Report.SoleOwner
    if Owner is None:
        raise ValueError("drawing orientation requires exactly one positioned view")
    (Position,) = Report.Positions
    Transform = ReadTransform(
        Archive.Require("Contents/Definition"), Position.ModelCenter
    )
    return OrientedView(Report.Inventory, Owner, Position, Transform)
