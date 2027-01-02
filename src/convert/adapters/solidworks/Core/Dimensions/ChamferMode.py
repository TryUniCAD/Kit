from dataclasses import replace as Replace
from math import degrees as Degrees, pi as PiValue

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# a saved angular dimension disambiguates chamfer modes that share a family code
def ChamferMode(
    Dimensions: tuple[NativeDimension, ...], FamilyCode: int | None
) -> tuple[str | None, float | None]:
    if FamilyCode != 1:
        return None, None
    Seconds = [Entry for Entry in Dimensions if Entry.name == "D2"]
    if not Seconds:
        return "equal_distance", None
    if len(Seconds) != 1:
        return None, None
    Angle = Seconds[0]
    Distance = [Entry for Entry in Dimensions if Entry.name == "D1"]
    if (
        Angle.kind != "angle"
        or not Angle.source_text.strip().endswith(("\u00b0", "deg"))
        or Angle.native_offset is None
        or Angle.native_value is None
        or not 0 < Angle.native_value < PiValue
        or len(Distance) != 1
        or Distance[0].kind != "distance"
        or Distance[0].native_stream is None
        or Angle.native_stream != Distance[0].native_stream
    ):
        return None, None
    return "distance_angle", Degrees(Angle.native_value)


# a named owned scalar confirms that the saved angle belongs to the chamfer
def BindFinishAngle(
    Dimension: NativeDimension, Owned: tuple[NativeScalar, ...], Stream: str
) -> NativeDimension:
    if Dimension.name != "D2" or Dimension.kind != "angle":
        return Dimension
    Scalars = [Entry for Entry in Owned if Entry.name == Dimension.name]
    if len(Scalars) != 1 or Scalars[0].object_id is None:
        return Dimension
    if (Scalars[0].value_offset, Scalars[0].value) != (
        Dimension.native_offset,
        Dimension.native_value,
    ):
        return Dimension
    return Replace(Dimension, native_stream=Stream)
