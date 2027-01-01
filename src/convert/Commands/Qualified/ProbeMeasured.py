from convert.adapters.base.AdapterProtocols import CadReaderAdapter
from convert.adapters.base.ContractTypes import KSourceType
from convert.adapters.Staging.SourceReplay import GetReplayMut, ReplaySource
from convert.api.ApiContext import GetRegistry


# probing must leave the measured reader at the original offset even when format selection fails
def ProbeMeasured(
    Source: KSourceType, SourceFormat: str | None
) -> tuple[KSourceType, CadReaderAdapter]:
    Replay = GetReplayMut(Source)
    Registry = GetRegistry()
    if SourceFormat:
        return Replay, Registry.GetReader(SourceFormat)
    if not isinstance(Replay, ReplaySource):
        return Replay, Registry.PickReader(Replay)
    Position = Replay.tell()
    try:
        return Replay, Registry.PickReader(Replay)
    finally:
        _ = Replay.seek(Position)
