from typing import Literal

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.TypedResolved.Curves.TypedCurve import TypedCurve
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedCurve import (
    ReadTypedCurve,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.Pockets.Circle.CheckToolArc import (
    CheckToolArc,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.Circle.ReadToolDrive import (
    ReadToolDrive,
)
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# only a driving dimension retains the authored scalar while a free circle retains its seam
def ReadToolCircle(Profile: ArchiveNode, Linked: NativeLink) -> tuple[
    CircleInput,
    Literal["radius", "diameter"] | None,
    NativeDimension | None,
    TypedCurve,
]:
    _ = RequireNative(Profile, "moProfileFeature_c")
    Sketch = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    Driver = ReadToolDrive(Profile, Sketch, Linked)
    CheckToolArc(Sketch, Driver is not None)
    Shape = ReadTypedCurve(Sketch, Linked)
    if Shape.KindValue != "circle" or Shape.IsFixed != (Driver is not None):
        raise ValueError("pocket circle has inconsistent centre ownership")
    Center, Marker = Shape.PointsValue
    RadialMode: Literal["radius", "diameter"] | None = None
    if Driver is None:
        Radius = Marker[0] - Center[0]
    else:
        RadialMode = "diameter" if Driver.kind == "diameter" else "radius"
        Radius = RequireScalar(Driver.native_value) / (
            2 if RadialMode == "diameter" else 1
        )
    Circle = CircleInput(Center, Radius, 19000)
    if any(
        Expected.hex() != Actual.hex()
        for Expected, Actual in zip(Circle.MarkerValue, Marker, strict=True)
    ):
        raise ValueError("pocket radius does not regenerate the positive local seam")
    return Circle, RadialMode, Driver, Shape
