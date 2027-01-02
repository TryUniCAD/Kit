from math import isfinite as IsFinite, sqrt as SquareRoot

from convert.Geometry.Revolve.SweepVector import CrossVector, DotVector
from interchange.geometry.Models.VectorSpace import SpaceVector


# the selected plane uses one reciprocal length because dividing each component independently changes the last bit
def HingeUnit(Vector: tuple[float, float, float]) -> tuple[float, float, float]:
    First, Second, Third = Vector
    Squared = (First * First + Second * Second) + Third * Third
    if not IsFinite(Squared) or Squared < 1e-17:
        raise ValueError("the hinge direction must be finite and nondegenerate")
    Inverse = 1.0 / SquareRoot(Squared)
    return Inverse * First, Inverse * Second, Inverse * Third


# the signed border order and four successive corner additions determine the actual centre and forward line
def HingeCorners(
    StartM: float, FinishM: float, Normal: tuple[float, float, float]
) -> tuple[
    tuple[float, float, float, float], tuple[SpaceVector, ...], SpaceVector, SpaceVector
]:
    if (
        not all(
            type(Value) in (float, int) and IsFinite(Value)
            for Value in (StartM, FinishM, *Normal)
        )
        or not StartM > 0.0 > FinishM
    ):
        raise ValueError(
            "the hinge requires ordered finite endpoints and a finite normal"
        )
    Direction = SpaceVector(*Normal)
    if (
        not Direction.x > 0.0 > Direction.y
        or Direction.z != 0.0
        or abs(DotVector(Direction, Direction) - 1.0) > 1e-14
    ):
        raise ValueError("the hinge requires an acute unit normal from the Right plane")
    Lower, Upper = -StartM, -FinishM
    Length = Upper - Lower
    Margin = Length * 0.05
    Borders = (Upper + Margin, Lower - Margin, Length + Margin, -Margin)
    if Length <= 1e-7 or not all(map(IsFinite, Borders)):
        raise ValueError("the hinge requires a measurable finite span")
    UpperU, LowerU, UpperV, LowerV = Borders
    Perimeter = ((LowerU, UpperV), (UpperU, UpperV), (UpperU, LowerV), (LowerU, LowerV))
    Horizontal = (0.0, 0.0, -1.0)
    Product = CrossVector(Direction, SpaceVector(*Horizontal))
    Vertical = HingeUnit((Product.x, Product.y, Product.z))
    Corners = tuple(
        tuple(
            0.0 + (ScaleU * AxisU + ScaleV * AxisV)
            for AxisU, AxisV in zip(Horizontal, Vertical, strict=True)
        )
        for ScaleU, ScaleV in Perimeter
    )
    Center = tuple(
        ((((0.0 + First) + Second) + Third) + Fourth) * 0.25
        for First, Second, Third, Fourth in zip(*Corners, strict=True)
    )
    DeltaX, DeltaY, DeltaZ = (
        (Point + Offset) - Point for Point, Offset in zip(Center, Normal, strict=True)
    )
    Forward = HingeUnit((DeltaX, DeltaY, DeltaZ))
    return (
        Borders,
        tuple(SpaceVector(*Corner) for Corner in Corners),
        SpaceVector(*Center),
        SpaceVector(*Forward),
    )
