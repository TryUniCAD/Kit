from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import isclose as IsClose, isfinite as IsFinite, ulp as UnitStep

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
        or not 0 <= Display.Decimals <= 12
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
    if (
        Scalar.object_id is None
        or Scalar.role != "driving"
        or len(Scalar.operands) != 1
        or not IsFinite(Exact)
        or not 0 < Exact < 1e12
        or Label[0] <= 0
        or IsClose(Exact, Label[0], rel_tol=1e-9, abs_tol=1e-9)
    ):
        return None
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Millimetres = Decimal(str(Scalar.value)) * 1000
        Step = Decimal(1).scaleb(-Display.Decimals)
        Shown = Decimal(str(Label[0]))
        # conversion noise can displace a lower half-up tie by a few binary steps
        Noise = Decimal(str(4 * UnitStep(Scalar.value))) * 1000
        if Millimetres.quantize(Step) != Shown and not (
            Noise < Step / 1000 and abs(Millimetres - (Shown - Step / 2)) <= Noise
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
