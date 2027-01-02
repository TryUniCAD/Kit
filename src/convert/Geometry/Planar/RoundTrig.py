from decimal import Context, Decimal, localcontext
from functools import cache as CacheValue, lru_cache as CacheAngles
from math import cos as Cosine, isfinite as IsFinite, sin as SineValue

# guard digits keep quadrant reduction stable when a cap angle approaches a right angle
KPrecision = 90

# bounded inputs leave enough precision after subtracting complete revolutions
KAngleLimit = 1.0e6

# application decimal settings must not change serialized geometry
KContext = Context(prec=KPrecision)


# reciprocal arguments let the alternating series converge rapidly for both terms of the circle constant
def ArcInverse(Divisor: int) -> Decimal:
    Power = Decimal(1) / Divisor
    Total = Power
    Square = Divisor * Divisor
    Bound = Decimal(10) ** -KPrecision
    Index = 1
    while Power > Bound:
        Power /= Square
        Piece = Power / (2 * Index + 1)
        Total = Total - Piece if Index % 2 else Total + Piece
        Index += 1
    return Total


# angle reduction requires more digits than the binary circle constant supplies
@CacheValue
def FullPeriod() -> Decimal:
    with localcontext(KContext):
        return 2 * (16 * ArcInverse(5) - 4 * ArcInverse(239))


# rounding both coordinates from one reduced angle makes oblique centres reproducible across operating systems
@CacheAngles(maxsize=1024)
def RoundTrig(Angle: float) -> tuple[float, float]:
    if not IsFinite(Angle) or abs(Angle) > KAngleLimit:
        raise ValueError("Angle is outside the exact trigonometry range")
    Period = FullPeriod()
    with localcontext(KContext):
        Exact = Decimal(Angle)
        Reduced = Exact - Period * (Exact / Period).to_integral_value()
        Square = Reduced * Reduced
        CosTerm, SinTerm = Decimal(1), Reduced
        CosTotal, SinTotal = CosTerm, SinTerm
        Bound = Decimal(10) ** -(KPrecision - 6)
        Index = 1
        while abs(CosTerm) > Bound or abs(SinTerm) > Bound:
            CosTerm = -CosTerm * Square / ((2 * Index - 1) * (2 * Index))
            SinTerm = -SinTerm * Square / ((2 * Index) * (2 * Index + 1))
            CosTotal += CosTerm
            SinTotal += SinTerm
            Index += 1
        return float(CosTotal), float(SinTotal)


# native trim readers retain host angle evaluation while authored portable sections require consistent endpoints
def TrimDirection(Angle: float, StableAngles: bool) -> tuple[float, float]:
    if StableAngles:
        return RoundTrig(Angle)
    return Cosine(Angle), SineValue(Angle)
