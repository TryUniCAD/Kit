from convert.adapters.solidworks.Archive.Config.ConfigGraph import ConfigGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.ExternalClass import ExternalClass
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor


# linked profile readers must inherit the complete configuration map without renumbering native aliases
def ConfigMapCursor(ConfigData: bytes, GraphValue: ConfigGraph) -> ArchiveCursor:
    Classes: dict[int, str] = {}
    Objects: dict[int, str] = {}
    for EntryValue in GraphValue.MapValue.EntriesValue:
        NodeValue = EntryValue.EntryValue
        if isinstance(NodeValue, (RuntimeClass, ExternalClass)):
            Classes[EntryValue.IndexValue] = NodeValue.NameValue
        elif isinstance(NodeValue, ArchiveNode):
            Objects[EntryValue.IndexValue] = NodeValue.ClassValue.NameValue
    if tuple(Objects.values()).count("moAtom_c") != 1:
        raise ArchiveError("saved rectangle requires one configured body atom")
    return ArchiveCursor(
        ConfigData, len(ConfigData), GraphValue.MapValue.CounterValue, Classes, Objects
    )
