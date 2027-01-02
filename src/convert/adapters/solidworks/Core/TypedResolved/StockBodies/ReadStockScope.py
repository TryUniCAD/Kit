from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.StockScope import (
    StockAtom,
    StockScope,
)


# a separate solid requires both owner fields to agree with the boss that lists its atom
def ReadOwnAtom(FeatureNode: ArchiveNode) -> tuple[ArchiveNode, int] | None:
    Fields = FeatureNode.FieldsValue
    if (
        Fields.get("has_f528") != 1
        or Fields.get("has_f530") != 0
        or Fields.get("f538") is not None
    ):
        return None
    Members = NativeRows(NativeRecord(Fields.get("f528")).get("items"))
    if len(Members) != 1:
        return None
    AtomNode = RequireNative(Members[0].get("o"), "moAtom_c")
    AtomFields = AtomNode.FieldsValue
    AtomId = AtomFields.get("f140")
    Owner = Fields.get("f08")
    if (
        type(AtomId) is not int
        or AtomId <= 0
        or type(Owner) is not int
        or Owner <= 0
        or AtomFields.get("body_kind") != 0
        or AtomFields.get("f130") != Owner
        or AtomFields.get("f12c") != Owner
        or [RowValue.get("v") for RowValue in NativeRows(Fields.get("f498"))]
        != [AtomId]
    ):
        return None
    return AtomNode, AtomId


# the body manager and the cut must name the same stored atoms before any body is split off
def ReadStockScope(
    Model: NativeModel, LinkValue: NativeLink, NodesValue: Mapping[int, ArchiveNode]
) -> StockScope | None:
    if len(Model.operations) < 3:
        return None
    *Stocks, Final = Model.operations
    if (
        any(Operation.kind != "join" for Operation in Stocks)
        or (Final.kind, Final.termination_code) != ("cut", 1)
        or any(Feature.Sweep is not None for Feature in Model.features)
    ):
        return None
    Owned = tuple(ReadOwnAtom(NodesValue[Stock.object_id]) for Stock in Stocks)
    Atoms = tuple(Entry for Entry in Owned if Entry is not None)
    Manager = NativeRecord(LinkValue.ConfigValue.RootValue.FieldsValue.get("fd88"))
    Listed = tuple(RowValue.get("o") for RowValue in NativeRows(Manager.get("atoms")))
    Fields = NodesValue[Final.object_id].FieldsValue
    Picks = NativeRows(NativeRecord(Fields.get("f548")).get("items"))
    if (
        len(Atoms) != len(Stocks)
        or len({AtomId for _, AtomId in Atoms}) != len(Stocks)
        or len(Listed) != len(Atoms)
        or any(
            Entry is not AtomNode
            for Entry, (AtomNode, _) in zip(Listed, Atoms, strict=True)
        )
        or Fields.get("has_f528") != 0
        or Fields.get("f544") != 1
        or len(Picks) != 1
    ):
        return None
    PickNode = RequireNative(Picks[0].get("o"), "moCompSolidBody_c")
    Named = [
        RowValue.get("v") for RowValue in NativeRows(PickNode.FieldsValue.get("refs"))
    ]
    Chosen = tuple(
        Stock.object_id
        for Stock, (_, AtomId) in zip(Stocks, Atoms, strict=True)
        if (PickNode.FieldsValue.get("f108"), Named) == (Stock.object_id, [AtomId])
    )
    if len(Chosen) != 1:
        return None
    return StockScope(
        tuple(
            StockAtom(Stock.object_id, AtomId, NativeNodeSpan(LinkValue, AtomNode))
            for Stock, (AtomNode, AtomId) in zip(Stocks, Atoms, strict=True)
        ),
        Chosen[0],
        Final.object_id,
        NativeNodeSpan(LinkValue, PickNode),
    )
