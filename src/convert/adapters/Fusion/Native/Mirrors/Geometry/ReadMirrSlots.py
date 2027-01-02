from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from convert.Formats.Fusion.BrepCodec.Journal.Writing.MakeEntityNode import (
    MakeEntityNode,
)


# typed reference closure proves complete disjoint body ownership even when history aliases archived revisions
def ReadMirrSlots(Table: LiveTable, RootRef: int) -> frozenset[int]:
    Pending = [RootRef]
    Owned: set[int] = set()
    while Pending:
        Reference = StableRef(Table, Pending.pop())
        if Reference in Owned:
            continue
        Owned.add(Reference)
        Entity = Table.Entities[Reference]
        if Entity is None:
            raise ValueError("Mirror history contains an absent live entity")
        NodeValue = MakeEntityNode(Entity)
        for KindValue, Value in NodeValue.Tokens:
            if KindValue == 12 and Value != -1:
                if type(Value) is not int:
                    raise ValueError("Mirror history contains invalid typed reference")
                Pending.append(Value)
    return frozenset(Owned)
