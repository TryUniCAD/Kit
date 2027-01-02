from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Views.CheckRotation import CheckRotation
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.assembly.TransformMatrix import TransformMatrix


# opposing scales or reflections can cancel so each input must be rigid before composition
def RigidValues(Matrix: TransformMatrix) -> tuple[float, ...]:
    if (
        type(CastValue(object, Matrix)) is not TransformMatrix
        or type(CastValue(object, Matrix.values)) is not tuple
        or len(Matrix.values) != 16
    ):
        raise ValueError("rigid placement requires a four by four transform")
    try:
        Values = tuple(RequireScalar(Value) for Value in Matrix.values)
        CheckRotation(Values[:3] + Values[4:7] + Values[8:11])
    except (TypeError, ValueError, OverflowError) as ErrorInfo:
        raise ValueError(
            "rigid placement requires a finite proper rotation and translation"
        ) from ErrorInfo
    if Values[12:] != (0.0, 0.0, 0.0, 1.0):
        raise ValueError("rigid placement requires an exact affine last row")
    return Values


# the parent rotates the local displacement before adding its own translation in millimetres
def ComposeRigid(Parent: TransformMatrix, Local: TransformMatrix) -> TransformMatrix:
    Outer = RigidValues(Parent)
    Inner = RigidValues(Local)
    Product = tuple(
        sum(Outer[Start + Index] * Inner[4 * Index + Column] for Index in range(4))
        for Start in range(0, 16, 4)
        for Column in range(4)
    )
    Result = TransformMatrix(Product)
    _ = RigidValues(Result)
    return Result
