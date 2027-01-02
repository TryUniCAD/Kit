from convert.adapters.base.ContractTypes import IsBinaryTarget, KTargetType
from convert.adapters.Staging.SeekSink import SeekSink
from convert.adapters.Staging.SinkExtentMut import SinkExtentMut

# policy refusals explain the complete precondition regardless of the stream implementation
KWholeSinkError = (
    "standalone native output requires an empty seekable binary stream at position zero"
)

# text destinations must establish the same boundary without accepting binary payloads
KTextSinkError = (
    "standalone output requires an empty seekable text stream at position zero"
)


# checking both cursor and extent refuses a prefix or stale tail without reading or truncating either
def CheckWholeSink(TargetValue: KTargetType, *, IsText: bool = False) -> SeekSink:
    Message = KTextSinkError if IsText else KWholeSinkError
    if IsBinaryTarget(TargetValue) == IsText or not isinstance(TargetValue, SeekSink):
        raise ValueError(Message)
    try:
        IsEmpty = (
            TargetValue.seekable()
            and TargetValue.writable()
            and TargetValue.tell() == 0
            and SinkExtentMut(TargetValue) == 0
        )
    except (OSError, TypeError, ValueError) as ErrorInfo:
        raise ValueError(Message) from ErrorInfo
    if not IsEmpty:
        raise ValueError(Message)
    return TargetValue
