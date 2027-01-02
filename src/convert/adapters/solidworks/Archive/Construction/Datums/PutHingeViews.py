from convert.adapters.solidworks.Archive.Construction.Datums.PlanHingeView import (
    PlanHingeView,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import RequireNode


# the top display clips the downward intersection after adding the native margin to each half span
def PutHingeViews(
    SystemValue: PartSystem,
    BoundsValue: tuple[tuple[float, float, float], tuple[float, float, float]],
) -> tuple[float, float]:
    _ = RequireNode(SystemValue.RootValue, "moPart_c")
    Lower, Upper = BoundsValue
    Spans = tuple(RequireScalar(Value) for Value in Upper)
    if (
        tuple(RequireScalar(Value) for Value in Lower) != (0.0, 0.0, 0.0)
        or len(Spans) != 3
        or min(Spans) <= 1e-7
        or set(SystemValue.SystemValues.PlaneValues) != {"x", "y", "z"}
    ):
        raise ValueError(
            "finite hinge requires positive origin stock and three principal supports"
        )
    CenterX, CenterY, CenterZ = (Value * 0.5 for Value in Spans)
    HalfX, HalfY, HalfZ = (Value * 0.5 + Value * 0.05 for Value in Spans)
    TopView = PlanHingeView(
        SystemValue, "y", (CenterX, 0.0, CenterZ), (HalfX, -HalfX, HalfZ, -HalfZ)
    )
    RightView = PlanHingeView(
        SystemValue, "x", (0.0, CenterY, CenterZ), (HalfZ, -HalfZ, HalfY, -HalfY)
    )
    Start = RequireScalar(CenterZ + HalfZ)
    Finish = CenterZ - HalfZ
    if (
        not CenterX - HalfX < 0.0 < RequireScalar(CenterX + HalfX)
        or not Start > 0.0 > Finish
    ):
        raise ValueError("finite hinge must cross the interior of the Top display")
    for Plane, Datum, Display, Corner in (TopView, RightView):
        Datum.FieldsValue.update(Display)
        Plane.FieldsValue["f6c0"] = Corner
    return Start, Finish
