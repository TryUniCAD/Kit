from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import isfinite as IsFinite
from re import fullmatch as FullMatch

from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import (
    KLinearKinds,
    NativeDimension,
)
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# a rounded sketch or feature length label can hide one exact named scalar
def RoundedSketch(
    Dimension: NativeDimension,
    Scalars: tuple[NativeScalar, ...],
    Display: LinearDisplay | None,
) -> NativeDimension | None:
    Label = FullMatch(
        r"(R|<MOD-DIAM>)?([0-9]{1,12}(?:[.][0-9]{1,12})?)",
        Dimension.source_text.strip(),
    )
    if (
        Dimension.kind not in KLinearKinds
        or not Dimension.name
        or Label is None
        or Label.group(1)
        not in {"radius": ("R", None), "diameter": ("<MOD-DIAM>",)}.get(
            Dimension.kind, (None,)
        )
        or Display is None
        or Display.UnitName != "mm"
        or Display.Decimals is None
        or not 0 <= Display.Decimals <= 12
    ):
        return None
    Named = [Candidate for Candidate in Scalars if Candidate.name == Dimension.name]
    if len(Named) != 1:
        return None
    Scalar = Named[0]
    if (
        Scalar.object_id is None
        or Scalar.role not in ("driving", "native")
        or (
            Scalar.role == "driving"
            and Dimension.kind != "diameter"
            and not Scalar.operands
        )
        or not IsFinite(Scalar.value)
        or not 0 < Scalar.value < 1e6
    ):
        return None
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Measured = Decimal(repr(Scalar.value)) * 1000
        if Measured.quantize(Decimal(1).scaleb(-Display.Decimals)) != Decimal(
            Label.group(2)
        ):
            return None
    return Replace(
        Dimension,
        value_mm=float(Measured),
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        operands=Scalar.operands or Dimension.operands,
    )
