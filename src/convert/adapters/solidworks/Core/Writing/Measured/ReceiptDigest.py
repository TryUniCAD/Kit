from hashlib import sha256 as CalcSha
from json import dumps as DumpJson


# the canonical digest ignores json layout while binding every reported native value
def ReceiptDigest(Receipt: dict[str, object]) -> str:
    return CalcSha(
        DumpJson(
            Receipt, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()
