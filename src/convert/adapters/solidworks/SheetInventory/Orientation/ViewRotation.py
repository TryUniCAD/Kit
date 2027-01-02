from itertools import combinations as Combinations
from math import hypot as Magnitude

from convert.adapters.solidworks.Container.PlaneBasis import KSavedBasis, KSavedVector

# drawing directions and rotation rows share the measured unit tolerance
KUnitTolerance = 1e-6


# a scaled norm keeps arbitrary binary values from overflowing during the unit check
def IsUnitVector(Vector: KSavedVector) -> bool:
    return abs(Magnitude(*Vector) - 1.0) < KUnitTolerance


# mutually perpendicular unit rows can still mirror a model unless the determinant is positive
def IsViewRotation(Matrix: KSavedBasis) -> bool:
    if not all(IsUnitVector(Basis) for Basis in Matrix):
        return False
    for First, Second in Combinations(Matrix, 2):
        Product = sum(
            LeftValue * Right for LeftValue, Right in zip(First, Second, strict=True)
        )
        if abs(Product) > KUnitTolerance:
            return False
    AxisX, AxisY, AxisZ = Matrix
    Determinant = (
        AxisX[0] * (AxisY[1] * AxisZ[2] - AxisY[2] * AxisZ[1])
        - AxisX[1] * (AxisY[0] * AxisZ[2] - AxisY[2] * AxisZ[0])
        + AxisX[2] * (AxisY[0] * AxisZ[1] - AxisY[1] * AxisZ[0])
    )
    return abs(Determinant - 1.0) < KUnitTolerance
