from xml.etree.ElementTree import Element

from convert.adapters.solidworks.SheetInventory.PaperRows import ReadPaperRows
from convert.adapters.solidworks.SheetInventory.ReadSavedSheet import ReadSavedSheet
from convert.adapters.solidworks.SheetInventory.SavedSheet import SavedSheet
from convert.adapters.solidworks.SheetInventory.SheetNames import CheckSheetNames
from convert.adapters.solidworks.SheetInventory.ViewIndex import ReadViewIndex
from convert.adapters.solidworks.SheetInventory.ViewOwners import CheckViewOwners


# format pseudo sheets interleave the saved sheets and cannot own model views
def ReadSheetList(Keywords: Element, Props: dict[str, str]) -> tuple[SavedSheet, ...]:
    if Keywords.tag != "Keywords":
        raise ValueError("drawing keyword root is missing")
    Papers = ReadPaperRows(Props["SW-All Sheet Format Data"])
    Positions = CheckSheetNames(Props, set(Papers))
    References = ReadViewIndex(Props["SW-Config-Model-View-Sheet-List"])
    Records: list[SavedSheet] = []
    Entries = Keywords.findall("Sheet")
    if len(Entries) != len(Keywords.findall(".//Sheet")):
        raise ValueError("drawing contains a nested sheet")
    for Entry in Entries:
        KindName = Entry.get("Type")
        if KindName == "Sheet Format" and Entry.find("View") is None:
            continue
        if KindName != "Sheet":
            raise ValueError("drawing keyword sheet has an unsupported type")
        Records.append(ReadSavedSheet(Entry, Papers, References, Positions))
    if len({Sheet.SheetId for Sheet in Records}) != len(Records) or len(Records) != len(
        Papers
    ):
        raise ValueError("drawing sheet identifiers do not cover the paper rows")
    if {Sheet.NameValue for Sheet in Records} != set(Papers):
        raise ValueError("drawing sheet names and paper rows disagree")
    Sheets = tuple(Records)
    CheckViewOwners(Keywords, Sheets, len(References))
    return Sheets
