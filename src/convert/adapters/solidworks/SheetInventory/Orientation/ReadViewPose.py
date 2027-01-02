from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.PlaneBasis import (
    KSavedBasis,
    KSavedVector,
    KUnitRows,
    MatrixAxes,
)
from convert.adapters.solidworks.SheetInventory.Orientation.ViewRotation import (
    KUnitTolerance,
    IsUnitVector,
    IsViewRotation,
)
from convert.adapters.solidworks.SheetInventory.Orientation.ViewTransform import (
    ViewTransform,
)
from interchange.geometry.Models.VectorSpace import SpaceVector

# each direction translation and matrix row contains three consecutive doubles
KVectorWidth = 24

# a front view can omit its matrix without omitting either vector or the flag
KShortPrefix = 2 * KVectorWidth + 1

# the common identity is unchanged by the row to column conversion
KIdentity = MatrixAxes(KUnitRows)

# the translation and model centre belong to separate streams and are compared in metres
KCenterTolerance = 1e-6


# tuple unpacking preserves three coordinates even for unaligned matrix rows
def ReadTriple(Definition: bytes, Offset: int) -> KSavedVector:
    First, Second, Third = UnpackFrom("<3d", Definition, Offset)
    return First, Second, Third


# only the negated centre in the transposed frame distinguishes a view from other direction records
def ReadViewPose(
    Definition: bytes,
    Center: KSavedVector,
    FactorOffset: int,
    Factor: float,
    Explicit: bool,
) -> ViewTransform | None:
    Offset = FactorOffset - KShortPrefix - (3 * KVectorWidth if Explicit else 0)
    if Offset < 0 or Definition[Offset + KVectorWidth] != int(Explicit):
        return None
    Direction = ReadTriple(Definition, Offset)
    if not IsUnitVector(Direction):
        return None
    Translation = ReadTriple(Definition, FactorOffset - KVectorWidth)
    if not all(abs(Value) < 1.0 for Value in Translation):
        return None
    Matrix: KSavedBasis = KIdentity
    if Explicit:
        Start = Offset + KVectorWidth + 1
        Matrix = (
            ReadTriple(Definition, Start),
            ReadTriple(Definition, Start + KVectorWidth),
            ReadTriple(Definition, Start + 2 * KVectorWidth),
        )
        if not IsViewRotation(Matrix):
            return None
    if any(
        abs(Normal - Matrix[Index][2]) >= KUnitTolerance
        for Index, Normal in enumerate(Direction)
    ):
        return None
    for Index, Shift in enumerate(Translation):
        Rotated = sum(Matrix[Column][Index] * Center[Column] for Column in range(3))
        if not abs(Shift + Rotated) < KCenterTolerance:
            return None
    return ViewTransform(
        Offset,
        SpaceVector(*Direction),
        Explicit,
        Matrix,
        SpaceVector(*Translation),
        Factor,
    )
