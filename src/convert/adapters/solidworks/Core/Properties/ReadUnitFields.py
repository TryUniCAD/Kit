from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Archive.Construction.Metadata.Properties.PropertyNames import (
    KPropertyValueNamespace,
    KUserPropertyFormat,
)

# only primary linear preferences and their independent system witnesses belong to this projection
KUnitFields = (
    "SW_UnitsLinear",
    "SW_UnitsLinearDecimalDisplay",
    "SW_UnitsLinearDecimalPlaces",
    "SW_UnitSystem",
    "SW_UnitsMassPropMass",
)


# an ambiguous preference must not supply a default or hide independent settings
def ReadUnitFields(Section: Element) -> dict[str, str]:
    if Section.get("fmtid", KUserPropertyFormat) != KUserPropertyFormat:
        return {}
    Values: dict[str, str] = {}
    for FieldName in KUnitFields:
        Items = Section.findall(f"property[@name='{FieldName}']")
        if len(Items) != 1 or len(Items[0]) != 1:
            continue
        Variant = Items[0][0]
        if (
            Variant.tag == f"{{{KPropertyValueNamespace}}}i4"
            and not Variant.attrib
            and not len(Variant)
            and not (Items[0].text or "").strip()
            and not (Variant.tail or "").strip()
        ):
            Values[FieldName] = (Variant.text or "").strip()
    return Values
