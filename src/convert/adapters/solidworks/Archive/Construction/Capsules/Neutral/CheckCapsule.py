from math import (
    cos as Cosine,
    dist as Distance,
    hypot as Magnitude,
    isfinite as IsFinite,
    pi as HalfTurn,
    sin as SineValue,
    ulp as UnitStep,
)

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry


# a closed ring alone does not establish that the lines join equal positive semicircles tangentially
def CheckCapsule(
    Points: tuple[tuple[float, float], ...],
    Right: ArcGeometry,
    LeftArc: ArcGeometry,
    ScaleValue: float,
) -> None:
    First, Second, Third, Fourth, LeftCenter, RightCenter = Points
    Radius = ReadStyleNum(Right.radius, "right capsule radius")
    if (
        len(set(Points)) != 6
        or Radius <= 0
        or ReadStyleNum(LeftArc.radius, "left capsule radius") != Radius
    ):
        raise ValueError(
            "capsule requires six distinct points and equal positive arc radii"
        )
    Radius *= ScaleValue
    DeltaX = RightCenter[0] - LeftCenter[0]
    DeltaY = RightCenter[1] - LeftCenter[1]
    Length = Magnitude(DeltaX, DeltaY)
    if not IsFinite(Length) or Length <= 0 or Radius <= 0:
        raise ValueError("capsule dimensions must remain representable in metres")
    Tolerance = 8 * UnitStep(HalfTurn)
    for Origin, Target in ((First, Second), (Fourth, Third)):
        Vector = (Target[0] - Origin[0], Target[1] - Origin[1])
        if Distance(Vector, (DeltaX, DeltaY)) > Length * Tolerance:
            raise ValueError(
                "capsule lines must follow the opposite sides of the centre segment"
            )
    RightAngle = ReadStyleNum(Right.start_angle, "right capsule start")
    LeftAngle = ReadStyleNum(LeftArc.start_angle, "left capsule start")
    if abs(LeftAngle - RightAngle - HalfTurn) > Tolerance:
        raise ValueError("capsule arc starts must be half a turn apart")
    for Curve, Center, Begin, Final, Angle, Sense in (
        (Right, RightCenter, Second, Third, RightAngle, 1.0),
        (LeftArc, LeftCenter, Fourth, First, LeftAngle, -1.0),
    ):
        Finish = ReadStyleNum(Curve.end_angle, "capsule end angle")
        Radial = (Sense * DeltaY / Length, -Sense * DeltaX / Length)
        if (
            abs(Finish - Angle - HalfTurn) > Tolerance
            or Distance((Cosine(Angle), SineValue(Angle)), Radial) > Tolerance
        ):
            raise ValueError(
                "capsule arcs must be positive semicircles tangent to both lines"
            )
        for Point, Factor in ((Begin, Radius), (Final, -Radius)):
            Vector = (Point[0] - Center[0], Point[1] - Center[1])
            Expected = (Radial[0] * Factor, Radial[1] * Factor)
            if Distance(Vector, Expected) > Radius * Tolerance:
                raise ValueError("capsule arcs must share the exact line endpoints")
