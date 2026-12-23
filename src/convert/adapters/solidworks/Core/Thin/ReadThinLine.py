from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Thin.ReadThinOrigin import ReadThinOrigin
from convert.adapters.solidworks.Core.Thin.ReadThinRules import ReadThinRules
from convert.adapters.solidworks.Core.Thin.ThinLine import ThinLine
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import ReadPointValue
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.geometry.Models.GeometryCurves import LineGeometry


# the actual saved line and local endpoints define an open profile without inferred closure
def ReadThinLine(LinkValue: NativeLink, Profile: ArchiveNode) -> ThinLine:
    Sketch = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    Fields = Sketch.FieldsValue
    Points, Lines = NativeRows(Fields.get("points")), NativeRows(Fields.get("lines"))
    if (
        len(Points) != 3
        or len(Lines) != 1
        or any(
            Fields.get(FieldName) != Value
            for FieldName, Value in (
                ("npoints", 3),
                ("nlines", 1),
                ("narcs", 0),
                ("nsplines", 0),
                ("f12c", 2),
                ("f128", 1),
                ("f130", 2),
                ("f134", 0),
            )
        )
        or Lines[0].get("flags") != 0
    ):
        raise ValueError(
            "thin profile geometry or state is outside the measured open line domain"
        )
    LineValue = NativeRecord(Lines[0].get("line"))
    Start, Finish = LineValue.get("fc8_s"), LineValue.get("fcc_s")
    if (
        type(Start) is not int
        or type(Finish) is not int
        or Start == Finish
        or not 0 <= Start < 3
        or not 0 <= Finish < 3
        or LineValue.get("f54") != 68
        or LineValue.get("ext") is not None
        or LineValue.get("group") is not None
        or LineValue.get("has_name") != 0
    ):
        raise ValueError("thin line endpoint or construction ownership differs")
    for FieldName in ("f08", "f0c"):
        if (
            type(LineValue.get(FieldName)) is not int
            or RequireScalar(LineValue[FieldName]) <= 0
        ):
            raise ValueError("thin line lacks actual permanent and creation identities")
    if any(
        Points[Index].get("kind") != 0
        or NativeRecord(Points[Index].get("point")).get("ext") is not None
        for Index in (Start, Finish)
    ):
        raise ValueError("thin endpoints are not local owned points")
    First, LastValue = (
        ReadPointValue(NativeRecord(Points[Index].get("point")))
        for Index in (Start, Finish)
    )
    Geometry = LineGeometry(First.point, LastValue.point)
    AxisValue, CoinValue, Distance, Parameter = ReadThinRules(
        Sketch, (Start, Finish), Geometry
    )
    Origin, Component, ProxySlot = ReadThinOrigin(LinkValue, Points, CoinValue, Start)
    return ThinLine(
        Sketch,
        Geometry,
        LineValue,
        AxisValue,
        CoinValue,
        Distance,
        Parameter,
        Origin,
        Component,
        ProxySlot,
        (Start, Finish),
    )
