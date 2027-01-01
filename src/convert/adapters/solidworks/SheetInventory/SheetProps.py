from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Archive.Construction.Metadata.Properties.PropertyNames import (
    KUserPropertyFormat,
)
from convert.adapters.solidworks.Core.ParseDisplay import KInformationTag
from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.Core.Properties.ReadPropVariant import ReadPropVariant

# the two layout indexes and four sheet selectors independently corroborate the keyword records
KSheetKeys = frozenset(
    (
        "SW-Current Sheet",
        "SW-Total Sheets",
        "SW-Sheet Name",
        "SW-All Sheet Names",
        "SW-All Sheet Format Data",
        "SW-Config-Model-View-Sheet-List",
    )
)


# only the property with the matching dictionary identity owns a saved layout value
def ReadSheetProps(RootValue: Element) -> dict[str, str]:
    Sections = RootValue.findall("propertySection")
    if RootValue.tag != KInformationTag or len(Sections) != 1:
        raise ValueError("drawing information requires one property section")
    Section = Sections[0]
    if (
        Section.get("name") != "UserDefinedProperties"
        or Section.get("fmtid") != KUserPropertyFormat
    ):
        raise ValueError("unexpected drawing information section")
    Result: dict[str, str] = {}
    Owners: set[int] = set()
    for Entry in Section.findall("property"):
        PropId = ReadPropId(Entry.get("pid"))
        if PropId in Owners:
            raise ValueError("duplicate drawing property identifier")
        Owners.add(PropId)
        Label = Entry.get("name", "")
        if Label not in KSheetKeys:
            continue
        Index = [
            Record
            for Record in Section.findall("propertyNameDictionaryElement")
            if Record.get("name") == Label
        ]
        if Label in Result or len(Index) != 1 or len(Entry) != 1:
            raise ValueError("ambiguous drawing property")
        if (
            Index[0].get("pid") != Entry.get("pid")
            or (Entry.text or "").strip()
            or (Entry[0].tail or "").strip()
        ):
            raise ValueError("inconsistent drawing property")
        Result[Label] = ReadPropVariant(Entry[0], "lpstr")
    if Result.keys() != KSheetKeys:
        raise ValueError("drawing information has missing sheet properties")
    return Result
