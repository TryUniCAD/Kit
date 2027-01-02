# a rounded display value may change the archived metre word when regenerating the same profile
def RingMillimetres(Value: float) -> float:
    from convert.adapters.solidworks.Core.Preparation.Readback.ExactMm import ExactMm

    return ExactMm(Value, Value / 0.001)
