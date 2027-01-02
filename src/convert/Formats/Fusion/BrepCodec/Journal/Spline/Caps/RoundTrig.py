from convert.Geometry.Planar.RoundTrig import (
    ArcInverse as ArcInverse,
    FullPeriod as FullPeriod,
    KAngleLimit as KAngleLimit,
    KContext as KContext,
    KPrecision as KPrecision,
    RoundTrig as RoundTrig,
)


# the round cosine contract needs a shared interpretation so extraordinary vertices remain compatible with surrounding patches
def RoundCosine(Angle: float) -> float:
    return RoundTrig(Angle)[0]


# the round sine contract needs a shared interpretation so extraordinary vertices remain compatible with surrounding patches
def RoundSine(Angle: float) -> float:
    return RoundTrig(Angle)[1]
