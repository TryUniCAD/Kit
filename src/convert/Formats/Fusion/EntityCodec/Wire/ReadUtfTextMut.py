from convert.Formats.Fusion.MetaCursor import MetaCursor
from convert.Formats.Fusion.SegmentCodec.Features.FeatureLimits import KMaxFeatureText


# attribute values require byte counted unicode without changing legacy ascii text rules
def ReadUtfTextMut(Cursor: MetaCursor) -> str:
    Length = Cursor.ReadCount(KMaxFeatureText)
    try:
        return Cursor.TakeBytes(Length).decode("utf-8")
    except UnicodeError as ErrorInfo:
        raise ValueError("Invalid Fusion entity utf8 text") from ErrorInfo
