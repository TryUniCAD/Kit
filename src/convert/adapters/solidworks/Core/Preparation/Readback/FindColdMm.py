from collections.abc import Callable
from math import isfinite as IsFinite, nextafter as NextFloat

# millimetre division moves a stored word by fewer steps than this
KFloatSteps = 4


# decimal authored lengths come first because several floats can share one stored metre word
def FindColdMm(Display: float, HasWord: Callable[[float], bool]) -> float:
    if not IsFinite(Display):
        raise ValueError("SOLIDWORKS cold length must be finite")
    Candidates = [round(Display, Digits) for Digits in range(17)]
    Candidates.append(Display)
    Lower = Upper = Display
    for _ in range(KFloatSteps):
        Lower, Upper = NextFloat(Lower, -float("inf")), NextFloat(Upper, float("inf"))
        Candidates += [Lower, Upper]
    for Candidate in Candidates:
        if HasWord(Candidate):
            return Candidate
    raise ValueError("SOLIDWORKS cold length has no exact millimetre source")
