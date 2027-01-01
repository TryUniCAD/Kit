from collections import Counter
from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.SheetInventory.SavedSheet import SavedSheet


# the document view index must independently account for every sheet view including repeated model links
def CheckViewOwners(
    RootValue: Element, Sheets: tuple[SavedSheet, ...], IndexedCount: int
) -> None:
    Details = [
        (Entry.NameValue, Entry.ModelPath, Entry.Description, Entry.ConfigId)
        for Sheet in Sheets
        for Entry in Sheet.Views
    ]
    GlobalViews = RootValue.findall("View")
    if len(RootValue.findall(".//View")) != len(GlobalViews) + len(Details):
        raise ValueError("drawing contains a view outside its expected owner")
    if len(Details) != IndexedCount or any(len(Entry) for Entry in GlobalViews):
        raise ValueError("drawing view ownership is incomplete")
    if len({Entry[0].casefold() for Entry in Details}) != len(Details):
        raise ValueError("drawing repeats a view name")
    Directory = Counter(
        (
            Entry.get("Name", ""),
            Entry.text or "",
            Entry.get("Description", ""),
            ReadPropId(Entry.get("id")),
        )
        for Entry in GlobalViews
    )
    if Directory != Counter(Details):
        raise ValueError("drawing keyword views disagree")
