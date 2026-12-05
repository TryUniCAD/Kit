from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.BrepCodec.Journal.Writing.MakeEntityNode import (
    MakeEntityNode,
)
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import AsmRecord


# unconsumed passive allocation alone cannot qualify additional geometry without complete identity to an independently checked active sketch
def CheckCacheClone(Snapshot: GeometryState) -> None:
    if Snapshot.Header.RootCount == 8 and ReadCacheGraph(Snapshot, 6) != ReadCacheGraph(
        Snapshot, 7
    ):
        raise ValueError(
            "Hole retained snapshot is not the complete selected sketch duplicate"
        )


# retained derived roots require complete typed graph equality without mistaking physical allocation addresses for semantic identity
def ReadCacheGraph(Snapshot: GeometryState, RootRef: int) -> tuple[AsmRecord, ...]:
    Pending = [RootRef]
    Mapped = {RootRef: 0}
    for Reference in Pending:
        if not 0 <= Reference < len(Snapshot.Entities):
            raise ValueError("Hole retained snapshot has a missing referenced record")
        Record = MakeEntityNode(Snapshot.Entities[Reference])
        for TagValue, Value in Record.Tokens:
            if TagValue != 12 or Value == -1:
                continue
            if type(Value) is not int:
                raise ValueError(
                    "Hole retained snapshot has an invalid typed reference"
                )
            if Value not in Mapped:
                Mapped[Value] = len(Pending)
                Pending.append(Value)
    Records: list[AsmRecord] = []
    for Reference in Pending:
        Record = MakeEntityNode(Snapshot.Entities[Reference])
        Records.append(
            AsmRecord(
                Record.Name,
                tuple(
                    (
                        TagValue,
                        (
                            Mapped[Value]
                            if TagValue == 12 and isinstance(Value, int) and Value != -1
                            else Value
                        ),
                    )
                    for TagValue, Value in Record.Tokens
                ),
            )
        )
    return tuple(Records)
