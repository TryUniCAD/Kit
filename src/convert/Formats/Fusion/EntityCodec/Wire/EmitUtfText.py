from struct import pack as PackValue

from convert.Formats.Fusion.SegmentCodec.Features.FeatureLimits import KMaxFeatureText


# attribute strings must retain their exact unicode bytes within the existing text limit
def EmitUtfText(Value: str) -> bytes:
    if type(Value) is not str or len(Value) > KMaxFeatureText:
        raise ValueError("Invalid Fusion entity utf8 text")
    try:
        Encoded = Value.encode("utf-8")
    except UnicodeError as ErrorInfo:
        raise ValueError("Invalid Fusion entity utf8 text") from ErrorInfo
    if len(Encoded) > KMaxFeatureText:
        raise ValueError("Oversized Fusion entity utf8 text")
    return PackValue("<I", len(Encoded)) + Encoded
