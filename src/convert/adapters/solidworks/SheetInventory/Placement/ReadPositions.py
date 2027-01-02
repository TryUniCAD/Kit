from math import isfinite as IsFinite
from struct import pack as PackValue, unpack_from as UnpackFrom

from convert.adapters.solidworks.SheetInventory.Placement.ViewPosition import (
    ViewPosition,
)
from interchange.geometry.Models.VectorSpace import SpaceVector

# each centre has a primary sheet record and a repeated position carrying its own view scale
KTwinStride = 384

# the primary record begins with three binary64 coordinates before its unit marker
KPointWidth = 24

# the marker only locates a possible primary record and cannot prove a view on its own
KUnitMarker = PackValue("<d", 1.0)

# the sheet outline and model bounds follow the start of the primary position
KOutlineOffset = 37

# the nine model values follow in centre maximum and minimum order
KModelOffset = 135

# the two displayed coordinates can differ in their last bits across the paired records
KCenterLimit = 1e-9


# only a complete pair with two planar centres can supply both the position and independent scale
def ReadPosition(DataValue: bytes, Offset: int) -> ViewPosition | None:
    FirstX, FirstY, FirstZ = UnpackFrom("<3d", DataValue, Offset)
    TwinX, TwinY, TwinZ, Scale = UnpackFrom("<4d", DataValue, Offset + KTwinStride)
    Coordinates = (FirstX, FirstY, TwinX, TwinY)
    if (
        FirstZ != 0.0
        or TwinZ != 0.0
        or not all(abs(Value) < 1_000_000.0 for Value in Coordinates)
        or not 0.01 <= Scale < 1000.0
        or abs(FirstX - TwinX) > KCenterLimit
        or abs(FirstY - TwinY) > KCenterLimit
    ):
        return None
    LeftEdge, Bottom, Right, Upper = UnpackFrom(
        "<4d", DataValue, Offset + KOutlineOffset
    )
    if not (
        LeftEdge < Right
        and Bottom < Upper
        and all(IsFinite(Value) for Value in (LeftEdge, Bottom, Right, Upper))
    ):
        return None
    Values = UnpackFrom("<9d", DataValue, Offset + KModelOffset)
    if not all(IsFinite(Value) for Value in Values) or not all(
        Values[Index + 6] <= Values[Index] <= Values[Index + 3] for Index in range(3)
    ):
        return None
    return ViewPosition(
        Offset,
        FirstX,
        FirstY,
        Scale,
        LeftEdge,
        Bottom,
        Right,
        Upper,
        SpaceVector(*Values[:3]),
        SpaceVector(*Values[6:]),
        SpaceVector(*Values[3:6]),
    )


# scanning by the primary marker bounds memory by the validated view count and retains coincident centres
def ReadPositions(DataValue: bytes, Expected: int) -> tuple[ViewPosition, ...]:
    Positions: list[ViewPosition] = []
    Cursor = KPointWidth
    TwinWidth = KPointWidth + len(KUnitMarker)
    while True:
        Marker = DataValue.find(KUnitMarker, Cursor)
        if Marker < 0:
            break
        Offset = Marker - KPointWidth
        if Offset + KTwinStride + TwinWidth > len(DataValue):
            break
        Cursor = Marker + 1
        Position = ReadPosition(DataValue, Offset)
        if Position is None:
            continue
        if Positions and Offset < Positions[-1].Offset + KTwinStride + TwinWidth:
            raise ValueError("drawing display position records overlap")
        Positions.append(Position)
        if len(Positions) > Expected:
            raise ValueError("drawing has extra display positions")
    if len(Positions) != Expected:
        raise ValueError(
            "drawing display position count disagrees with the model view index"
        )
    return tuple(Positions)
