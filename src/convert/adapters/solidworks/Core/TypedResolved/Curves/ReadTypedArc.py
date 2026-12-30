from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import LocalPointSlot
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedCurve import (
    KFixedCode,
    KOtherTables,
)
from convert.adapters.solidworks.Core.TypedResolved.Curves.TypedArc import TypedArc
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import (
    NativeNodeSpan,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative

# relation codes and the point handles that each one stores
KArcRelations = {
    KFixedCode: ("log_g1", "fixed", ("h1",)),
    25: ("log_g2", "horizontal", ("h1", "h2")),
    26: ("log_g2", "vertical", ("h1", "h2")),
}


# one open arc with three stored points is an exact path without any closed profile
def ReadTypedArc(SketchNode: ArchiveNode, LinkValue: NativeLink) -> TypedArc:
    Fields = SketchNode.FieldsValue
    ArcRows = NativeRows(Fields.get("arcs") or ())
    if len(ArcRows) != 1 or any(
        Fields.get(TableName) for TableName in (*KOtherTables, "ellipses")
    ):
        raise ValueError("typed sketch does not hold one arc")
    ArcValue = NativeRecord(ArcRows[0].get("arc"))
    Points = tuple(
        NativeRecord(NativeRecord(RowValue.get("point")).get("pos"))
        for RowValue in NativeRows(Fields.get("points"))
    )
    Slots = tuple(ArcValue.get(NameValue) for NameValue in ("fdc_s", "fc8_s", "fcc_s"))
    if len(Points) != 3 or set(Slots) != {0, 1, 2}:
        raise ValueError("typed arc needs its own centre start and end points")
    Roles = dict(zip(Slots, ("center", "start", "end"), strict=True))
    return TypedArc(
        tuple(
            (
                RequireScalar(Points[SlotValue].get("x")),
                RequireScalar(Points[SlotValue].get("y")),
            )
            for SlotValue in Slots
            if isinstance(SlotValue, int)
        ),
        ReadArcRules(Fields, Roles),
        NativeNodeSpan(LinkValue, SketchNode),
    )


# a relation that this table cannot name keeps the whole arc on the marker reader
def ReadArcRules(
    Fields: Mapping[str, object], Roles: Mapping[object, str]
) -> tuple[tuple[str, tuple[str, ...]], ...]:
    Tables = NativeRecord(Fields.get("dims"))
    Result: list[tuple[str, tuple[str, ...]]] = []
    for TableName in ("log_g1", "log_g2"):
        for RowValue in NativeRows(Tables.get(TableName) or ()):
            Relation = NativeRecord(RowValue.get("d"))
            RelationCode = Relation.get("f80")
            if not isinstance(RelationCode, int) or RelationCode not in KArcRelations:
                raise ValueError("typed arc has a relation without a proven meaning")
            Owner, KindValue, Handles = KArcRelations[RelationCode]
            if Owner != TableName:
                raise ValueError("typed arc relation is stored in another table")
            Result.append(
                (
                    KindValue,
                    tuple(
                        Roles[
                            LocalPointSlot(
                                RequireNative(Relation.get(Handle), "sgPointHandle")
                            )
                        ]
                        for Handle in Handles
                    ),
                )
            )
    return tuple(Result)
