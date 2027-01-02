from math import isfinite as IsFinite
from struct import pack as PackValue, unpack_from as UnpackFrom
from sys import float_info as FloatInfo

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.SheetInventory.CheckSheetRoot import DefinitionBounds
from convert.adapters.solidworks.SheetInventory.Orientation.ReadViewPose import (
    KShortPrefix,
    ReadViewPose,
)
from convert.adapters.solidworks.SheetInventory.Orientation.ViewTransform import (
    ViewTransform,
)
from interchange.geometry.Models.VectorSpace import SpaceVector

# the definition factor stays near unity even for a custom sheet scale
KFactorTolerance = 1e-9

# doubles in the accepted interval have only two possible high words on either side of unity
KFactorEnds = tuple(
    PackValue("<d", Bound)[4:]
    for Bound in (1.0 - KFactorTolerance, 1.0 + KFactorTolerance)
)


# scanning from the factor preserves unaligned records and the short form at the very end
def ReadTransform(Definition: bytes, Center: SpaceVector) -> ViewTransform:
    try:
        Point = (
            RequireScalar(Center.x),
            RequireScalar(Center.y),
            RequireScalar(Center.z),
        )
    except (TypeError, OverflowError) as Error:
        raise ValueError("drawing model centre requires finite coordinates") from Error
    if any(abs(Value) > FloatInfo.max / 4.0 for Value in Point):
        raise ValueError("drawing model centre exceeds the safe rotation range")
    Lower, Upper = DefinitionBounds(Definition)
    Result = None
    for Marker in KFactorEnds:
        Cursor = Lower + KShortPrefix + 4
        while (Location := Definition.find(Marker, Cursor, Upper)) >= 0:
            Cursor = Location + 1
            FactorOffset = Location - 4
            (Factor,) = UnpackFrom("<d", Definition, FactorOffset)
            if not IsFinite(Factor) or abs(Factor - 1.0) > KFactorTolerance:
                continue
            for Explicit in (False, True):
                Candidate = ReadViewPose(
                    Definition, Point, FactorOffset, Factor, Explicit
                )
                if Candidate is None or Candidate.Offset < Lower:
                    continue
                if Result is not None:
                    raise ValueError("drawing view has multiple matching transforms")
                Result = Candidate
    if Result is None:
        raise ValueError("drawing view has no matching transform")
    return Result
