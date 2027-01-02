from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Archive.Construction.Metadata.Properties.PropertyNames import (
    KPropertyValueNamespace,
    KUserPropertyFormat,
)

# only primary linear preferences and their independent system witnesses belong to this projection
KUnitFields = {
    "SW_UnitsLinear": "22",
    "SW_UnitsLinearDecimalDisplay": "23",
    "SW_UnitsLinearDecimalPlaces": "24",
    "SW_UnitSystem": "21",
    "SW_UnitsMassPropMass": "37",
}


# scalar binding needs the original inch context even when display ownership cannot be published
def ReadUnitFields(Section: Element) -> tuple[dict[str, str], set[str]]:
    Values: dict[str, str] = {}
    Verified: set[str] = set()
    for FieldName, SlotId in KUnitFields.items():
        Items = Section.findall(f"property[@name='{FieldName}']")
        if len(Items) != 1 or len(Items[0]) != 1:
            continue
        Variant = Items[0][0]
        if Variant.tag != f"{{{KPropertyValueNamespace}}}i4":
            continue
        Values[FieldName] = (Variant.text or "").strip()
        if (
            Section.get("fmtid") == KUserPropertyFormat
            and Items[0].attrib == {"name": FieldName, "pid": SlotId}
            and len(Section.findall(f"property[@pid='{SlotId}']")) == 1
            and not Variant.attrib
            and not len(Variant)
            and not (Items[0].text or "").strip()
            and not (Variant.tail or "").strip()
        ):
            Verified.add(FieldName)
    return Values, Verified
