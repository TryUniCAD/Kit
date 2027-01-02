from math import cos as Cosine, pi as HalfTurn, sin as SineAngle

from pytest import approx as Approx

from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch


# matching directions instead of angle origins allows whole turns without admitting reversed or exchanged semicircles
def AssertCapRing(Profile: Sketch, Authored: Sketch, Scale: float) -> None:
    assert not Profile.constraints and not Profile.parameter_ids
    assert Profile.closed_profile_entity_ids == (
        tuple(Entry.id for Entry in Profile.entities),
    )
    for Actual, Expected in zip(Profile.entities, Authored.entities, strict=True):
        assert (
            Actual.kind == Expected.kind
            and not Actual.construction
            and not Actual.fixed
        )
        Curve, Source = Actual.geometry, Expected.geometry
        if isinstance(Source, LineGeometry):
            assert isinstance(Curve, LineGeometry)
            for Point, Target in ((Curve.start, Source.start), (Curve.end, Source.end)):
                assert (Point.x, Point.y) == Approx(
                    (Scale * Target.x, Scale * Target.y), abs=1e-9
                )
        else:
            assert isinstance(Curve, ArcGeometry) and isinstance(Source, ArcGeometry)
            assert (Curve.center.x, Curve.center.y, Curve.radius) == Approx(
                (
                    Scale * Source.center.x,
                    Scale * Source.center.y,
                    Scale * Source.radius,
                ),
                abs=1e-9,
            )
            assert Curve.end_angle - Curve.start_angle == Approx(HalfTurn, abs=1e-10)
            assert (Cosine(Curve.start_angle), SineAngle(Curve.start_angle)) == Approx(
                (Cosine(Source.start_angle), SineAngle(Source.start_angle)), abs=1e-10
            )
