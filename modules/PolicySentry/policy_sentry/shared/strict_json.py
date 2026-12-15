import json
import math


def _constant(value):
    raise ValueError("non-finite JSON number")


def _float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite JSON number")
    return number


def _integer(value):
    number = int(value)
    if -(1 << 63) <= number <= (1 << 64) - 1:
        return number
    return _float(value)


def _validate(value):
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            item.encode("utf-8", "strict")
        elif isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, dict):
            pending.extend(item.keys())
            pending.extend(item.values())

def loads(data):
    text = data.decode("utf-8", "strict")
    value = json.loads(text, parse_constant=_constant, parse_float=_float, parse_int=_integer)
    _validate(value)
    return value
