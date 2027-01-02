from math import dist as Distance, isclose as IsClose, isfinite as IsFinite
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.Inch.BindInch import BindInch
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# a closed marker with a center and circumference point independently measures the circle
def CircleSize(Marker: NativeMarker, Markers: tuple[NativeMarker, ...]) -> float | None:
    Endpoints = Marker.endpoint_indices
    if (
        Endpoints is None
        or Endpoints[0] != Endpoints[1]
        or Marker.semantic != "reference"
        or Marker.data[86:102] != b"\xfe\xff\xff\xff" * 4
    ):
        return None
    CenterIndex = int(UnpackFrom("<H", Marker.data, 84)[0])
    if not 0 <= Endpoints[0] < len(Markers) or CenterIndex >= len(Markers):
        return None
    Center = Markers[CenterIndex].coordinates_mm
    EdgePoint = Markers[Endpoints[0]].coordinates_mm
    if Center is None or EdgePoint is None:
        return None
    Diameter = 2 * Distance(Center, EdgePoint)
    return Diameter if IsFinite(Diameter) and Diameter > 0 else None


# a stale display record can share a driving name only when both operands prove the same circle
def BindInchCircle(
    Dimension: NativeDimension,
    Named: tuple[NativeScalar, ...],
    Markers: tuple[NativeMarker, ...],
    Decimals: int | None,
) -> NativeDimension:
    if (
        Dimension.kind != "diameter"
        or Dimension.inch_display_value is None
        or Dimension.native_offset is not None
        or not Dimension.source_text.startswith("<MOD-DIAM>")
        or len(Named) != 2
    ):
        return Dimension
    Display, Driver = Named
    if (
        Display.role != "display"
        or Driver.role != "driving"
        or Display.object_id is None
        or Driver.object_id != Display.object_id + 1
        or Display.name != Dimension.name
        or Driver.name != Dimension.name
        or len(Display.operands) != 1
        or len(Driver.operands) != 1
        or Display.operands[0].offset >= Driver.name_offset
    ):
        return Dimension
    First, Second = Display.operands[0], Driver.operands[0]
    if (
        First.kind_code != Second.kind_code
        or not 0x8000 <= First.kind_code < 0xFFFF
        or First.entity_index != Second.entity_index
    ):
        return Dimension
    Bound = BindInch(Dimension, {Dimension.name: (Driver,)}, Decimals)
    if Bound.value_mm is None or Bound.value_mm <= 0:
        return Dimension
    Circles = [
        (Marker.object_index, Diameter)
        for Marker in Markers
        if (Diameter := CircleSize(Marker, Markers)) is not None
    ]
    Index = Second.entity_index + 1
    Indexed = [Value for CircleIndex, Value in Circles if CircleIndex == Index]
    Matching = [
        CircleIndex
        for CircleIndex, Value in Circles
        if IsClose(Value, Bound.value_mm, rel_tol=1e-9, abs_tol=1e-9)
    ]
    if len(Indexed) != 1 or Matching != [Index]:
        return Dimension
    return Bound


# existing diameter callers retain the same binding during reader integration
PairedInchDiameter = BindInchCircle
