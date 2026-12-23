from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import (
    LocalPointSlot,
    ReadOriginComp,
    ReadOriginPoint,
    ReadPointValue,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# an origin coincidence must reach the current part datum through its actual external point ghost
def ReadThinOrigin(
    LinkValue: NativeLink,
    Points: tuple[Mapping[str, object], ...],
    CoinValue: Mapping[str, object],
    Start: int,
) -> tuple[ArchiveNode, ArchiveNode, int]:
    if any(
        CoinValue.get(FieldName) != Value
        for FieldName, Value in (("f80", 9), ("f68", 0), ("f90", 2), ("f94", 0))
    ):
        raise ValueError("thin origin coincidence is not the active saved rule")
    Slots = tuple(
        LocalPointSlot(RequireNative(CoinValue.get(FieldName), "sgPointHandle"))
        for FieldName in ("h1", "h2")
    )
    if len(set(Slots)) != 2 or any(not 0 <= Index < len(Points) for Index in Slots):
        raise ValueError("thin coincidence operands are invalid")
    External = tuple(
        Index
        for Index in Slots
        if NativeRecord(Points[Index].get("point")).get("ext") is not None
    )
    if len(External) != 1 or set(Slots) != {Start, External[0]}:
        raise ValueError("thin coincidence does not bind the actual first endpoint")
    Proxy = NativeRecord(Points[External[0]].get("point"))
    if (
        Points[External[0]].get("kind") != 1
        or Proxy.get("fe4") != 6
        or Proxy.get("f20") != 1
    ):
        raise ValueError("thin origin proxy has an unqualified source state")
    Component = ReadOriginComp(LinkValue, Proxy)
    Centre = ReadPointValue(Proxy)
    Origin, _, _ = ReadOriginPoint(LinkValue, Component, Centre)
    if ReadPointValue(NativeRecord(Points[Start].get("point"))) != Centre:
        raise ValueError("thin endpoint differs from its owned origin")
    return Origin, Component, External[0]
