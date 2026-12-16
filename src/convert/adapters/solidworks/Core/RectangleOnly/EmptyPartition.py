from struct import error as StructError

from convert.adapters.solidworks.Archive.Partition.CheckXmtGraph import CheckXmtGraph
from convert.adapters.solidworks.Archive.Partition.ReadActiveNodes import (
    ReadActiveNodes,
)
from convert.adapters.solidworks.Archive.Partition.ReadXmtHistory import ReadXmtHistory
from convert.adapters.solidworks.Container.Parasolid import ParasolidPayload
from convert.Geometry.ReadParaSection import ReadEmptyFrame


# a complete empty active world and its matching history qualify the retained body state
def IsRectPartEmpty(Partition: bytes, Payloads: tuple[ParasolidPayload, ...]) -> bool:
    if tuple(Value.kind for Value in Payloads) != ("partition", "deltas"):
        return False
    Active, History = Payloads
    First = ReadEmptyFrame(Partition, 0, len(Active.data))
    if First is None:
        return False
    HistoryFrame = ReadEmptyFrame(Partition, First.End, len(History.data))
    if HistoryFrame is None or HistoryFrame.End != len(Partition):
        return False
    try:
        Nodes = ReadActiveNodes(First.Data)
        CheckXmtGraph(Nodes)
        if len(Nodes) != 1 or Nodes[1].Integer("body"):
            return False
        ReadXmtHistory(HistoryFrame.Data, Nodes)
    except (KeyError, IndexError, ValueError, StructError):
        return False
    return True
