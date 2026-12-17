from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderClass
from convert.adapters.solidworks.Archive.Maps.ArchiveMaps import ArchiveMaps
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadTypedNode import ReadTypedMut
from convert.adapters.solidworks.Core.AxisHeader.UniqueAxisCreations import (
    AxisCreations,
)


# creation records carry producer identity even when the resolved feature has no surface stamp
def AxisHeaderLogs(HeaderData: bytes) -> dict[int, tuple[int, str, int]]:
    Reader = GraphReader(BinaryReader(HeaderData), ArchiveMaps(1), ReadAxisHeadMut)
    try:
        RootNode = ReadTypedMut(Reader, "moHeader_c")
        if RootNode is None:
            return {}
        LogList = ArchiveNode.RequireNode(RootNode.FieldsValue["logs"])
        return AxisCreations(LogList)
    except (KeyError, TypeError, ValueError):
        return {}


# legacy headers can supply the complete typed log list before their version specific tail
def ReadAxisHeadMut(Reader: GraphReader, HeaderNode: ArchiveNode) -> None:
    if HeaderNode.ClassValue != RuntimeClass("moHeader_c", 1):
        ReadHeaderClass(Reader, HeaderNode)
        return
    for _ in range(2):
        if ReadTypedMut(Reader, "su_CStringArray") is None:
            raise ValueError("header log preamble has no string array")
    HeaderNode.FieldsValue["logs"] = ReadTypedMut(Reader, "suObList")
