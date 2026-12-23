from math import hypot as Hypot, isclose as IsClose
from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import LocalPointSlot
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.geometry.Models.GeometryCurves import LineGeometry


# saved rule rosters must identify the actual directed line and its live length without additional constraints
def ReadThinRules(
    Sketch: ArchiveNode, Slots: tuple[int, int], Geometry: LineGeometry
) -> tuple[Mapping[str, object], Mapping[str, object], ArchiveNode, ArchiveNode]:
    Dimensions = NativeRecord(Sketch.FieldsValue.get("dims"))
    if tuple(Dimensions.get(FieldName) for FieldName in ("ng2", "nlog1", "nlog2")) != (
        1,
        1,
        1,
    ) or any(
        Dimensions.get(FieldName) != 0
        for FieldName in (
            "ng1",
            "ng3",
            "noffset",
            "nlog3",
            "niso",
            "nlinpatt",
            "nlincon",
            "ncircpatt",
            "ncirccon",
            "n7c0",
            "n9f0",
            "ngroup",
        )
    ):
        raise ValueError("thin profile has unsupported additional rule rosters")
    AxisRows, CoinRows, DistRows = (
        NativeRows(Dimensions.get(FieldName))
        for FieldName in ("log_g1", "log_g2", "val_g2")
    )
    if any(len(Records) != 1 for Records in (AxisRows, CoinRows, DistRows)):
        raise ValueError("thin rule counts differ from their actual rosters")
    AxisValue, CoinValue = NativeRecord(AxisRows[0].get("d")), NativeRecord(
        CoinRows[0].get("d")
    )
    if (
        AxisValue.get("f80") not in (4, 5)
        or any(AxisValue.get(FieldName) != 0 for FieldName in ("f68", "f94"))
        or LocalPointSlot(RequireNative(AxisValue.get("h1"), "sgLineHandle")) != 0
    ):
        raise ValueError("thin axis does not constrain the actual line")
    Distance = RequireNative(DistRows[0].get("d"), "sgPntPntDist")
    Fields = Distance.FieldsValue
    if (
        any(
            Fields.get(FieldName) != Value
            for FieldName, Value in (
                ("f80", 1),
                ("f68", 0),
                ("f90", 2),
                ("f94", 0),
                ("fa0", 0),
            )
        )
        or tuple(
            LocalPointSlot(RequireNative(Fields.get(FieldName), "sgPointHandle"))
            for FieldName in ("h1", "h2")
        )
        != Slots
    ):
        raise ValueError("thin distance does not drive the actual endpoints")
    Parameter = RequireNative(Fields.get("f28"), "moLengthParameter_c")
    Length = RequireScalar(Parameter.FieldsValue.get("f58")) * 1000
    if (
        Parameter.FieldsValue.get("f68") != 0
        or Length <= 0
        or not IsClose(
            Hypot(Geometry.end.x - Geometry.start.x, Geometry.end.y - Geometry.start.y),
            Length,
            rel_tol=1e-9,
            abs_tol=1e-9,
        )
        or (AxisValue["f80"] == 4 and Geometry.start.y != Geometry.end.y)
        or (AxisValue["f80"] == 5 and Geometry.start.x != Geometry.end.x)
    ):
        raise ValueError("thin source geometry contradicts its live constraints")
    return AxisValue, CoinValue, Distance, Parameter
