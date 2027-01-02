from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.Staging.CheckWholeSink import CheckWholeSink
from convert.adapters.Staging.SinkExtentMut import SinkExtentMut
from convert.adapters.Staging.SinkLengths import SinkLengths


# whole file acceptance follows the actual caller sink bounds before and after its only write
def WriteWholeMut(TargetValue: KTargetType, Payload: bytes | str) -> None:
    Output = CheckWholeSink(TargetValue, IsText=isinstance(Payload, str))
    Writer = getattr(TargetValue, "write", None)
    if not callable(Writer):
        raise TypeError("destination must be a writable stream")
    Lengths = SinkLengths(Output, Payload)
    WrittenCount = Writer(Payload)
    Position = Output.tell()
    if (
        (WrittenCount is not None and WrittenCount != len(Payload))
        or Position not in Lengths
        or SinkExtentMut(Output) != Position
    ):
        raise OSError("incomplete standalone destination write")
