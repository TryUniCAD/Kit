from xml.etree.ElementTree import ParseError  # noqa: DUO107

from convert.adapters.base.SafeParsing import ParseUntrusted
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.Properties.ReadUnitFields import ReadUnitFields

# source display metadata lives outside the feature and geometry streams
KInformationStream = "docProps/ISolidWorksInformation.xml"

# source display metadata must come from the expected property document
KInformationTag = "{http://schemas.openxmlformats.org/officeDocument/2006/SolidworksInformation-properties}Properties"

# confirmed source display codes give lengths a reliable unit context
KLinearUnits = {"0": "mm", "3": "in"}

# custom systems can share the same primary length so system and mass must independently agree
KUnitSystems = {("0", "5", "2"): "MMGS", ("3", "3", "4"): "IPS"}


# canonical projection needs source display precision to qualify exact inch scalars
def ParseDisplay(Content: bytes) -> LinearDisplay | None:
    if not Content:
        return None
    try:
        RootValue = ParseUntrusted(Content)
    except (ParseError, ValueError):
        return None
    if RootValue.tag != KInformationTag:
        return None
    SectionList = RootValue.findall("propertySection[@name='UserDefinedProperties']")
    if len(SectionList) != 1:
        return None
    Values, Verified = ReadUnitFields(SectionList[0])
    Linear = Values.get("SW_UnitsLinear", "")
    UnitName = KLinearUnits.get(Linear)
    if UnitName is None:
        return None
    Places = Values.get("SW_UnitsLinearDecimalPlaces", "")
    IsDecimal = Values.get("SW_UnitsLinearDecimalDisplay") == "1"
    Decimals: int | None = None
    if IsDecimal and len(Places) == 1 and Places in "0123456789":
        Decimals = int(Places)
    System = Values.get("SW_UnitSystem", "")
    MassCode = Values.get("SW_UnitsMassPropMass", "")
    return LinearDisplay(
        UnitName,
        Decimals,
        UnitSystem=(
            KUnitSystems.get((Linear, System, MassCode))
            if {"SW_UnitsLinear", "SW_UnitSystem", "SW_UnitsMassPropMass"} <= Verified
            else None
        ),
        UnitsVerified="SW_UnitsLinear" in Verified,
        PlacesVerified={"SW_UnitsLinearDecimalDisplay", "SW_UnitsLinearDecimalPlaces"}
        <= Verified,
    )
