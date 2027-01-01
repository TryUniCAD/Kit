from pathlib import PureWindowsPath
from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.SheetInventory.SavedView import SavedView


# the short model name and selected configuration must agree with the path indexed for this exact owner
def ReadSheetView(
    Entry: Element,
    SheetName: str,
    References: dict[tuple[str, str], tuple[str, int, str]],
) -> SavedView:
    ViewName = Entry.get("Name", "")
    LinkName = Entry.text or ""
    Description = Entry.get("Description", "")
    Reference = References.get((SheetName, ViewName))
    if (
        len(Entry)
        or not ViewName.strip()
        or not Description.strip()
        or Reference is None
    ):
        raise ValueError("drawing sheet view has no unique index entry")
    Configuration, ConfigId, SavedPath = Reference
    if (
        not LinkName
        or LinkName.casefold() != PureWindowsPath(SavedPath).name.casefold()
        or Description != Configuration
        or ReadPropId(Entry.get("id")) != ConfigId
    ):
        raise ValueError("drawing model reference or configuration mismatch")
    return SavedView(ViewName, LinkName, Description, SavedPath, ConfigId)
