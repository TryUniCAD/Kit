from convert.adapters.solidworks.SheetInventory.DrawingNotes import DrawingNotes
from convert.adapters.solidworks.SheetInventory.InspectSheets import ReadInventory


# text inspection must preserve duplicate and empty records without mistaking nested markup for a plain caption
def InspectNotes(Payload: bytes) -> DrawingNotes:
    _, Inventory, Keywords = ReadInventory(Payload)
    Direct = Keywords.findall("Note")
    Count = sum(
        1
        for Entry in Keywords.iter()
        if Entry.tag.rsplit("}", 1)[-1].casefold() == "note"
    )
    if Count != len(Direct):
        raise ValueError("drawing notes must be direct unqualified Note elements")
    if any(len(Entry) or Entry.attrib for Entry in Direct):
        raise ValueError("drawing note has unsupported structure or attributes")
    return DrawingNotes(Inventory, tuple(Entry.text or "" for Entry in Direct))
