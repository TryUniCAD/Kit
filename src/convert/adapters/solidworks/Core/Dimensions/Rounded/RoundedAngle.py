from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import degrees as Degrees, isfinite as IsFinite, pi as CirclePi
from re import fullmatch as FullMatch

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# a trimmed angle label can hide one exact named feature scalar at an unknown display precision
def RoundedAngle(
    Dimension: NativeDimension,
    Scalars: tuple[NativeScalar, ...],
) -> NativeDimension | None:
    Label = FullMatch(
        r"([0-9]{1,3}(?:[.]([0-9]{1,12}))?)\D?", Dimension.source_text.strip()
    )
    if Dimension.kind != "angle" or not Dimension.name or Label is None:
        return None
    Named = [Candidate for Candidate in Scalars if Candidate.name == Dimension.name]
    if len(Named) != 1:
        return None
    Scalar = Named[0]
    if (
        Scalar.object_id is None
        or Scalar.role not in ("driving", "native")
        or not IsFinite(Scalar.value)
        or not 0 < Scalar.value < 2 * CirclePi
    ):
        return None
    Shown = Decimal(Label.group(1))
    Digits = len(Label.group(2) or "")
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Measured = Decimal(repr(Degrees(Scalar.value)))
        if Measured == Shown or not any(
            Measured.quantize(Decimal(1).scaleb(-Places)) == Shown
            for Places in range(Digits, 13)
        ):
            return None
    return Replace(
        Dimension,
        value_mm=Degrees(Scalar.value),
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        operands=Scalar.operands,
    )
