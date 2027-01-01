from collections.abc import Iterable

from convert.Commands.Qualified.ReadPartFields import ReadPartFields
from interchange.serialization.GetRecordType import GetRecordType
from interchange.serialization.Wire import ResolveField


# conflicting aliases can erase the original locator before the measured projection is recognized
def ReadModelFields(Pairs: Iterable[tuple[str, object]]) -> dict[str, object]:
    Fields = ReadPartFields(Pairs)
    WireName = Fields.get("$type")
    if isinstance(WireName, str):
        Record = GetRecordType({"$type": WireName})
        ResolvedNames = {
            ResolveField(Record, NameValue)
            for NameValue in Fields
            if NameValue != "$type"
        }
        if len(ResolvedNames) != len(Fields) - 1:
            raise ValueError("Measured part JSON lost or changed fields during import")
    return Fields
