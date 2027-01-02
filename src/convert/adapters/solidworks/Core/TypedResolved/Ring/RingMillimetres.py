from math import isfinite as IsFinite


# a rounded display value may change the archived metre word when regenerating the same profile
def RingMillimetres(Value: float) -> float:
    from convert.adapters.solidworks.Core.Preparation.Readback.ExactMm import ExactMm

    Display = Value / 0.001
    if IsFinite(Display) and (Display * 0.001).hex() == Value.hex():
        return Display
    return ExactMm(Value, Display)
