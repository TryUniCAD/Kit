from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import LocalPointSlot
from convert.adapters.solidworks.Core.TypedResolved.Curves.TypedCurve import TypedCurve
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import (
    NativeNodeSpan,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative

# relation code for a point that cannot move in its sketch
KFixedCode = 17

# any other saved entity could change what the closed profile is
KOtherTables = ("lines", "texts", "parabolas", "splines", "parametric", "blocks")


# only one full circle or ellipse without other curves is a closed profile by itself
def ReadTypedCurve(SketchNode: ArchiveNode, LinkValue: NativeLink) -> TypedCurve:
    Fields = SketchNode.FieldsValue
    Curves = tuple(
        (KindValue, NativeRecord(RowValue.get(FieldName)))
        for KindValue, TableName, FieldName in (
            ("circle", "arcs", "arc"),
            ("ellipse", "ellipses", "ellipse"),
        )
        for RowValue in NativeRows(Fields.get(TableName) or ())
    )
    if len(Curves) != 1 or any(Fields.get(TableName) for TableName in KOtherTables):
        raise ValueError("typed sketch does not hold one closed curve")
    ((KindValue, CurveValue),) = Curves
    if CurveValue.get("fc8_s") != CurveValue.get("fcc_s"):
        raise ValueError("typed curve is not closed")
    Points = tuple(
        NativeRecord(NativeRecord(RowValue.get("point")).get("pos"))
        for RowValue in NativeRows(Fields.get("points"))
    )
    CentreSlot = CurveValue.get("fdc_s")
    if type(CentreSlot) is not int or not 0 <= CentreSlot < len(Points):
        raise ValueError("typed curve has no centre point")
    return TypedCurve(
        KindValue,
        tuple(
            (RequireScalar(Point.get("x")), RequireScalar(Point.get("y")))
            for Point in (
                Points[CentreSlot],
                *Points[:CentreSlot],
                *Points[CentreSlot + 1 :],
            )
        ),
        HasFixedPoint(Fields, CentreSlot),
        NativeNodeSpan(LinkValue, SketchNode),
    )


# the unary relation counts only when its local handle selects the curve centre
def HasFixedPoint(Fields: Mapping[str, object], CentreSlot: int) -> bool:
    Relations = tuple(
        NativeRecord(RowValue.get("d"))
        for RowValue in NativeRows(NativeRecord(Fields.get("dims")).get("log_g1") or ())
    )
    return any(
        Relation.get("f80") == KFixedCode
        and LocalPointSlot(RequireNative(Relation.get("h1"), "sgPointHandle"))
        == CentreSlot
        for Relation in Relations
    )
