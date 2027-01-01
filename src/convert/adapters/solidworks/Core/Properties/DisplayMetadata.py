from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream


# display settings must survive neutral serialization without changing the physical units of geometry
def DisplayMetadata(Display: LinearDisplay | None) -> dict[str, str | int]:
    if Display is None or not Display.UnitsVerified:
        return {}
    Metadata: dict[str, str | int] = {
        "source_display_units": Display.UnitName,
        "source_display_units_stream": KInformationStream,
    }
    if Display.Decimals is not None and Display.PlacesVerified:
        Metadata["source_display_decimal_places"] = Display.Decimals
    if Display.UnitSystem is not None:
        Metadata["source_display_unit_system"] = Display.UnitSystem
    return Metadata
