from io import BytesIO as ByteStream
from io import StringIO as TextStream

from interchange import CadDocument

from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.ContractTypes import IsBinaryTarget
from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.registry.RegistryErrors import RegistryError
from convert.adapters.registry.ThroughProof import HasThroughProof
from convert.adapters.base.WholeStreamWriter import WholeStreamWriter
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.base.WritePolicy import RunCheckedMut
from convert.adapters.base.WriteResult import WriteResult
from convert.adapters.Staging.WriteWholeMut import WriteWholeMut


# stream writes stage payloads so policy failures never mutate caller owned destinations
def WriteStreamMut(
    DocumentData: CadDocument,
    AdapterData: CadWriterAdapter,
    TargetData: KTargetType,
    OptionsData: WriteOptions,
    AllowCarrier: bool,
    NeedSelfContained: bool,
) -> WriteResult:
    StagedStream = ByteStream() if IsBinaryTarget(TargetData) else TextStream()
    ResultData = RunCheckedMut(
        DocumentData,
        AdapterData,
        StagedStream,
        OptionsData,
        AllowCarrier,
        NeedSelfContained,
    )
    if ResultData.OutputPath is not None:
        raise RegistryError("stream writer returned a filesystem path")
    PayloadData = StagedStream.getvalue()
    IsNative = isinstance(AdapterData, WholeStreamWriter) and AdapterData.IsWholeStream
    if IsNative and not isinstance(PayloadData, bytes):
        raise RegistryError("standalone stream writer returned nonbinary output")
    if IsNative or HasThroughProof(DocumentData, AdapterData):
        WriteWholeMut(TargetData, PayloadData)
        return ResultData
    WriterData = getattr(TargetData, "write", None)
    if not callable(WriterData):
        raise TypeError("destination must be a writable path or stream")
    WrittenCount = WriterData(PayloadData)
    if WrittenCount is not None and WrittenCount != len(PayloadData):
        raise OSError(
            f"short destination write: expected {len(PayloadData)}, wrote {WrittenCount}"
        )
    return ResultData
