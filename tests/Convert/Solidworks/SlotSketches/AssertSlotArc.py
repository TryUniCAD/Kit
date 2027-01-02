from math import cos as Cosine, pi as HalfTurn, sin as SineValue

from pytest import approx as Approx

from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.Sketch import Sketch


# positive curve intervals must preserve which end of the authored path owns each cap for either travel direction
def AssertSlotArc(Profile: Sketch, Start: float, Sweep: float, SlotArea: float) -> None:
    assert Profile.closed_profile_entity_ids == (
        ("slot/outer", "slot/end", "slot/inner", "slot/start"),
    )
    assert Profile.attributes["slot.area_mm2"] == Approx(SlotArea)
    assert Profile.attributes["slot.perimeter_mm"] == Approx(
        40.0 * abs(Sweep) + 6.0 * HalfTurn
    )
    AxisLine, Outer, LastCap, Inner, FirstCap = (
        Entry.geometry for Entry in Profile.entities
    )
    Lower = min(Start, Start + Sweep)
    for Curve, Radius in ((AxisLine, 20.0), (Outer, 23.0), (Inner, 17.0)):
        assert isinstance(Curve, ArcGeometry)
        assert (Curve.center.x, Curve.center.y) == Approx((0.0, 0.0), abs=1e-10)
        assert Curve.radius == Approx(Radius)
        assert Curve.end_angle - Curve.start_angle == Approx(abs(Sweep))
        assert (Cosine(Curve.start_angle), SineValue(Curve.start_angle)) == Approx(
            (Cosine(Lower), SineValue(Lower))
        )
    Sense = 1.0 if Sweep > 0 else -1.0
    for Curve, Angle, Facing in (
        (FirstCap, Start, -Sense),
        (LastCap, Start + Sweep, Sense),
    ):
        assert isinstance(Curve, ArcGeometry) and Curve.radius == 3.0
        assert Curve.end_angle - Curve.start_angle == Approx(HalfTurn)
        assert (Curve.center.x, Curve.center.y) == Approx(
            (20.0 * Cosine(Angle), 20.0 * SineValue(Angle)), abs=1e-10
        )
        Middle = Curve.start_angle + HalfTurn / 2
        assert (Cosine(Middle), SineValue(Middle)) == Approx(
            (-Facing * SineValue(Angle), Facing * Cosine(Angle))
        )
