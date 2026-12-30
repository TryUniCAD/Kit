from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from re import fullmatch as FullMatch
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.Inch.InchDecimal import InchDecimal
from convert.adapters.solidworks.Core.Inch.InchScalar import IsRoundedInch
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# native finish measurements must agree with the displayed precision before replacing rounded text
def IsFinishDisplay(
    Dimension: NativeDimension, Scalar: NativeScalar, Display: LinearDisplay
) -> bool:
    TextValue = Dimension.source_text.strip()
    Precision = Display.Decimals
    if (
        Precision is None
        or not 0 <= Precision <= 12
        or not FullMatch(r"[0-9]{1,12}(?:[.][0-9]{1,12})?", TextValue)
    ):
        return False
    if Display.UnitName == "in":
        InDisplay = InchDecimal(TextValue)
        return (
            InDisplay is not None
            and InDisplay[1] <= Precision
            and IsRoundedInch(InDisplay[0], Scalar.value, Precision)
        )
    if Display.UnitName != "mm":
        return False
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        NativeMm = Decimal(str(Scalar.value)) * 1000
        return NativeMm.quantize(Decimal(1).scaleb(-Precision)) == Decimal(TextValue)


# an independent mirror inside the same feature bounds corroborates its named length
def ReadFinishDim(
    Dimension: NativeDimension,
    Scalar: NativeScalar,
    DataValue: bytes,
    FeatureStart: int,
    MirrorDelta: int,
    Display: LinearDisplay,
    Stream: str,
) -> NativeDimension:
    MirrorOffset = Scalar.value_offset - FeatureStart + MirrorDelta
    if (
        Scalar.object_id is None
        or not FeatureStart < Scalar.name_offset < Scalar.value_offset
        or not 0 < Scalar.value < 1e9
        or not 0 <= MirrorOffset <= len(DataValue) - 8
        or UnpackFrom("<d", DataValue, MirrorOffset)[0] != Scalar.value
        or not IsFinishDisplay(Dimension, Scalar, Display)
    ):
        return Dimension
    return Replace(
        Dimension,
        value_mm=Scalar.value * 1000,
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        native_stream=Stream,
        operands=Scalar.operands,
        inch_display_value=None,
    )
