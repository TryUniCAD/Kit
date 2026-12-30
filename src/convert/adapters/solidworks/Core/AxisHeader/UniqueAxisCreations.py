from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Core.AxisHeader.AxisLogStamps import AxisLogStamps


# a creation time must distinguish a single retained feature within the selected configuration
def AxisCreations(LogList: ArchiveNode) -> dict[int, tuple[int, str, int]]:
    Entries = LogList.FieldsValue["items"]
    if not isinstance(Entries, tuple):
        return {}
    Creations: dict[int, tuple[int, str, int]] = {}
    Ambiguous: set[int] = set()
    Owners: set[int] = set()
    Historical: set[int] = set()
    for Entry in CastValue(tuple[object, ...], Entries):
        LogNode = ArchiveNode.RequireNode(Entry)
        if LogNode.ClassValue != RuntimeClass("moLogs_c", 1):
            return {}
        Identity = LogNode.FieldsValue["id"]
        FeatureName = LogNode.FieldsValue["name"]
        if not isinstance(Identity, int) or not isinstance(FeatureName, str):
            return {}
        if Identity in Owners:
            Historical.add(Identity)
        Owners.add(Identity)
        for Action, TimeWord, Offset in AxisLogStamps(LogNode):
            if Action == 0:
                if TimeWord in Creations:
                    Ambiguous.add(TimeWord)
                Creations[TimeWord] = (Identity, FeatureName, Offset)
            if Action == 2:
                Historical.add(Identity)
    return {
        TimeWord: Record
        for TimeWord, Record in Creations.items()
        if TimeWord not in Ambiguous and Record[0] not in Historical
    }
