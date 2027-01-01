from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Archive.Construction.Metadata.Properties.PropertyNames import (
    KUserPropertyFormat,
)
from convert.adapters.solidworks.Core.ParseDisplay import KInformationTag
from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId
from convert.adapters.solidworks.Core.Properties.ReadPropNames import ReadPropNames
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

# the three sheet selectors may share their identifier with a parenthesized dictionary label
KSheetAliases = {
    KeyName: f"{KeyName}({KeyName.removeprefix('SW-')})"
    for KeyName in ("SW-Current Sheet", "SW-Total Sheets", "SW-Sheet Name")
}

# neither a case variant nor a dictionary alias can claim a second value for a selected property
KFoldedKeys = frozenset(
    KeyName.casefold() for KeyName in (*KSheetKeys, *KSheetAliases.values())
)


# the short name is mandatory and any longer selector label must have the same identifier
def CheckSheetKey(Label: str, PropId: int, Index: dict[str, int]) -> None:
    if Index.get(Label) != PropId:
        raise ValueError("drawing property has no matching dictionary identity")
    Alias = KSheetAliases.get(Label)
    for NameValue, Ident in Index.items():
        if Ident == PropId and NameValue not in (Label, Alias):
            raise ValueError("drawing property has an unexpected dictionary alias")
        if Alias is not None and NameValue.casefold() == Alias.casefold():
            if NameValue != Alias or Ident != PropId:
                raise ValueError("drawing sheet selector alias is inconsistent")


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
    Dictionary = ReadPropNames(Section)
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
        CheckSheetKey(Label, PropId, Dictionary)
        if Label in Result or len(Entry) != 1:
            raise ValueError("ambiguous drawing property")
        if (Entry.text or "").strip() or (Entry[0].tail or "").strip():
            raise ValueError("inconsistent drawing property")
        Result[Label] = ReadPropVariant(Entry[0], "lpstr")
    if Result.keys() != KSheetKeys:
        raise ValueError("drawing information has missing sheet properties")
    return Result
