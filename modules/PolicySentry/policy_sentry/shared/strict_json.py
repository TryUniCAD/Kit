import json as JsonTools
import math as MathTools


# nonfinite constants are not accepted by the upstream decoder
def ParseConst(ValueText):
    raise ValueError("non-finite JSON number")


# finite floats preserve the upstream treatment of overflow
def ParseFloat(ValueText):
    Number = float(ValueText)
    if not MathTools.isfinite(Number):
        raise ValueError("non-finite JSON number")
    return Number


# integer bounds preserve upstream integer and floating point representation
def ParseInt(ValueText):
    Number = int(ValueText)
    if -(1 << 63) <= Number <= (1 << 64) - 1:
        return Number
    return ParseFloat(ValueText)


# valid unicode strings must not contain unpaired surrogate code points
def CheckStrings(ValueInfo):
    Pending = [ValueInfo]
    while Pending:
        ItemInfo = Pending.pop()
        if isinstance(ItemInfo, str):
            ItemInfo.encode("utf-8", "strict")
        elif isinstance(ItemInfo, list):
            Pending.extend(ItemInfo)
        elif isinstance(ItemInfo, dict):
            Pending.extend(ItemInfo.keys())
            Pending.extend(ItemInfo.values())


# strict decoding prevents malformed policies from being silently accepted
def Loads(DataBytes):
    TextValue = DataBytes.decode("utf-8", "strict")
    ValueInfo = JsonTools.loads(
        TextValue, parse_constant=ParseConst, parse_float=ParseFloat, parse_int=ParseInt
    )
    CheckStrings(ValueInfo)
    return ValueInfo
