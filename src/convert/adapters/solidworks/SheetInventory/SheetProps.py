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

# a case variant cannot claim a second value for a selected sheet property
KFoldedKeys = frozenset(KeyName.casefold() for KeyName in KSheetKeys)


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
    Dictionary = tuple(
        (Record.get("name", ""), ReadPropId(Record.get("pid")))
        for Record in Section.findall("propertyNameDictionaryElement")
    )
    for Entry in Section.findall("property"):
        PropId = ReadPropId(Entry.get("pid"))
        if PropId in Owners:
            raise ValueError("duplicate drawing property identifier")
        Owners.add(PropId)
        Label = Entry.get("name", "")
        if Label not in KSheetKeys:
            if Label.casefold() in KFoldedKeys:
                raise ValueError("ambiguous drawing property name")
            continue
        Index = [
            (NameValue, Ident)
            for NameValue, Ident in Dictionary
            if Ident == PropId or NameValue.casefold() == Label.casefold()
        ]
        if Label in Result or Index != [(Label, PropId)] or len(Entry) != 1:
            raise ValueError("ambiguous drawing property")
        if (Entry.text or "").strip() or (Entry[0].tail or "").strip():
            raise ValueError("inconsistent drawing property")
        Result[Label] = ReadPropVariant(Entry[0], "lpstr")
    if Result.keys() != KSheetKeys:
        raise ValueError("drawing information has missing sheet properties")
    return Result
