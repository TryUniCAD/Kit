from math import (
    cos as Cosine,
    dist as Distance,
    hypot as Magnitude,
    isfinite as IsFinite,
    pi as HalfTurn,
    remainder as Remainder,
    sin as SineValue,
    sqrt as SquareRoot,
    tau as FullTurn,
    ulp as UnitStep,
)

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry


# a translated profile loses coordinate precision before subtracting its centres and endpoints
def CheckCapSides(
    Points: tuple[tuple[float, float], ...],
    Radius: float,
    Tolerance: float,
) -> tuple[float, float, float, float]:
    First, Second, Third, Fourth, LeftCenter, RightCenter = Points
    DeltaX = RightCenter[0] - LeftCenter[0]
    DeltaY = RightCenter[1] - LeftCenter[1]
    Length = Magnitude(DeltaX, DeltaY)
    Rounding = 4 * max(UnitStep(Value) for Point in Points for Value in Point)
    if not IsFinite(Length) or Rounding > min(Length, Radius) * SquareRoot(
        UnitStep(1.0)
    ):
        raise ValueError("capsule dimensions must remain representable in metres")
    for Origin, Target in ((First, Second), (Fourth, Third)):
        Vector = (Target[0] - Origin[0], Target[1] - Origin[1])
        if Distance(Vector, (DeltaX, DeltaY)) > Length * Tolerance + Rounding:
            raise ValueError(
                "capsule lines must follow the opposite sides of the centre segment"
            )
    return DeltaX, DeltaY, Length, Rounding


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
    Tolerance = 8 * UnitStep(HalfTurn)
    DeltaX, DeltaY, Length, Rounding = CheckCapSides(Points, Radius, Tolerance)
    RightAngle = ReadStyleNum(Right.start_angle, "right capsule start")
    LeftAngle = ReadStyleNum(LeftArc.start_angle, "left capsule start")
    if abs(Remainder(LeftAngle - RightAngle - HalfTurn, FullTurn)) > Tolerance:
        raise ValueError("capsule arc starts must be half a turn apart")
    for Curve, Center, Begin, Final, Angle, Sense in (
        (Right, RightCenter, Second, Third, RightAngle, 1.0),
        (LeftArc, LeftCenter, Fourth, First, LeftAngle, -1.0),
    ):
        Finish = ReadStyleNum(Curve.end_angle, "capsule end angle")
        Radial = (Cosine(Angle), SineValue(Angle))
        ExpectedAxis = (-Sense * Radial[1] * Length, Sense * Radial[0] * Length)
        if (
            abs(Finish - Angle - HalfTurn) > Tolerance
            or Distance((DeltaX, DeltaY), ExpectedAxis) > Length * Tolerance + Rounding
        ):
            raise ValueError(
                "capsule arcs must be positive semicircles tangent to both lines"
            )
        for Point, Factor in ((Begin, Radius), (Final, -Radius)):
            Vector = (Point[0] - Center[0], Point[1] - Center[1])
            Expected = (Radial[0] * Factor, Radial[1] * Factor)
            if Distance(Vector, Expected) > Radius * Tolerance + Rounding:
                raise ValueError("capsule arcs must share the exact line endpoints")
