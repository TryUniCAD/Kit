from collections.abc import Iterable
from json import dumps as DumpJson, loads as LoadJson

from convert.adapters.registry.ResearchWrite import KResearchReadStatus
from convert.Commands.Qualified.ReadPartFields import ReadPartFields
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument
from interchange.serialization.GetRecordType import GetRecordType
from interchange.serialization.Wire import ResolveField

# the original self identity lets a moved document prove its source without opening that path
KLocatorField = "solidworks.part_locator"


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


# the raw text also covers a locator hidden by a later metadata field or a unicode escape
def CheckPartJson(TextValue: str, Document: CadDocument) -> None:
    Measured = KLocatorField in Document.metadata
    if not Measured and not any(
        Marker in TextValue for Marker in (KLocatorField, KResearchReadStatus, "\\u")
    ):
        return
    Original = LoadJson(TextValue, object_pairs_hook=ReadModelFields)
    if Measured:
        Canonical = DumpJson(
            Original, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        if Canonical != ToJson(Document, IndentSize=None):
            raise ValueError("Measured part JSON lost or changed fields during import")
