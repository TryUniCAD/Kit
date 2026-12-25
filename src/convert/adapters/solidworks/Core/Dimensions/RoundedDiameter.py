from dataclasses import replace as Replace
from math import (
    inf as Infinity,
    isclose as IsClose,
    isfinite as IsFinite,
    nextafter as NextAfter,
)

from convert.adapters.solidworks.Core.Inch.InchDecimal import InchDecimal
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar
from interchange.Features.DistanceParam import KLengthFactors


# a rounded diameter label can hide an exact driving scalar on the same feature
def RoundedDiameter(
    Dimension: NativeDimension,
    Scalars: tuple[NativeScalar, ...],
    Display: LinearDisplay | None,
) -> NativeDimension | None:
    if (
        Dimension.kind != "diameter"
        or not Dimension.name
        or not Dimension.source_text.startswith("<MOD-DIAM>")
        or Display is None
        or Display.UnitName != "mm"
        or Display.Decimals is None
    ):
        return None
    Label = InchDecimal(Dimension.source_text)
    if Label is None or Label[1] > Display.Decimals or Label[0] != Dimension.value_mm:
        return None
    Named = [
        ScalarValue for ScalarValue in Scalars if ScalarValue.name == Dimension.name
    ]
    if len(Named) != 1:
        return None
    Scalar = Named[0]
    Exact = Scalar.value * KLengthFactors["m"]
    HalfStep = 0.5 * 10**-Display.Decimals
    Lower = NextAfter(NextAfter(Label[0] - HalfStep, -Infinity), -Infinity)
    Upper = NextAfter(NextAfter(Label[0] + HalfStep, Infinity), Infinity)
    if (
        Scalar.object_id is None
        or Scalar.role != "driving"
        or len(Scalar.operands) != 1
        or not IsFinite(Exact)
        or Exact <= 0
        or Label[0] <= 0
        or IsClose(Exact, Label[0], rel_tol=1e-9, abs_tol=1e-9)
        or not Lower <= Exact <= Upper
    ):
        return None
    return Replace(
        Dimension,
        value_mm=Exact,
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        operands=Scalar.operands,
    )
