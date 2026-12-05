from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.BrepCodec.Journal.Writing.MakeEntityNode import (
    MakeEntityNode,
)


# reference closure assigns every cached geometric and attribute record to one actual source root
def ReadCacheSlots(Snapshot: GeometryState, RootRef: int) -> frozenset[int]:
    Pending = [RootRef]
    Owned: set[int] = set()
    while Pending:
        Reference = Pending.pop()
        if Reference in Owned:
            continue
        if not 0 <= Reference < len(Snapshot.Entities):
            raise ValueError("Hole snapshot root has a missing referenced record")
        Owned.add(Reference)
        Record = MakeEntityNode(Snapshot.Entities[Reference])
        for TagValue, Value in Record.Tokens:
            if TagValue != 12 or Value == -1:
                continue
            if type(Value) is not int:
                raise ValueError("Hole snapshot has an invalid typed reference")
            Pending.append(Value)
    return frozenset(Owned)
