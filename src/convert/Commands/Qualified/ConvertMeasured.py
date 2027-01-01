from pathlib import Path as FilePath
from typing import cast as CastValue

from convert.adapters.base.ContractTypes import KSourceType, KTargetType
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.adapters.Staging.SourceReplay import GetReplayMut, ReplaySource
from convert.api.ApiContext import GetRegistry
from convert.Commands.CheckPortable import CheckPortable
from convert.Commands.Qualified.ExportPartJson import ExportPartJson
from convert.Commands.Qualified.MeasureTarget import MeasureTarget
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.ReadConversion import ReadConversion
from convert.Commands.Qualified.RestorePart import RestorePart
from convert.engine.CheckInputAlias import CheckInputAlias
from convert.engine.EngineResult import ConversionResult
from convert.Formats.SourceFormat import ResolveFormat


# measured interchange must prove the original part before removing or rebuilding its native records
def ConvertMeasured(
    Source: KSourceType,
    Target: KTargetType,
    SourceFormat: str | None,
    DestFormat: str | None,
    ReadOpts: ReadOptions,
    WriteOpts: WriteOptions,
) -> ConversionResult | None:
    Writer = MeasureTarget(Target, DestFormat, WriteOpts)
    if Writer is None:
        return None
    CheckInputAlias(Source, Target)
    Registry = GetRegistry()
    Replay = GetReplayMut(Source)
    Position = Replay.tell() if isinstance(Replay, ReplaySource) else 0
    Reader = (
        Registry.GetReader(SourceFormat)
        if SourceFormat
        else Registry.PickReader(Replay)
    )
    if isinstance(Replay, ReplaySource):
        _ = Replay.seek(Position)
    IsExport = type(Writer) is JsonAdapter
    if IsExport and not ReadOpts.strict:
        raise ValueError("Measured part interchange requires a strict read")
    Document = ReadConversion(
        Replay,
        Reader,
        Writer,
        ReadOpts.configuration,
        IncludeBrep=ReadOpts.include_brep,
        IncludeTess=ReadOpts.include_tessellation,
        StrictMode=ReadOpts.strict,
    )
    Values = dict(WriteOpts.values)
    IsRestore = (
        type(Reader) is JsonAdapter
        and KPartLocator in Document.metadata
        and type(Writer) is SldprtWriter
    )
    if IsRestore and not ReadOpts.strict:
        raise ValueError("Measured part interchange requires a strict read")
    if IsExport:
        if (
            type(CastValue(object, Reader)) is not SldprtAdapter
            or type(Registry.GetWriter(KPartFormatId)) is not SldprtWriter
        ):
            raise ValueError(
                "Measured JSON export requires the registered SOLIDWORKS part adapters"
            )
        Document = ExportPartJson(Document, Values)
        CheckPortable(Document, WriterQualifiedPart=True)
    elif IsRestore:
        CheckPortable(Document, WriterQualifiedPart=True)
        Locator = (
            str(FilePath(Target).expanduser().resolve())
            if isinstance(Target, (str, FilePath))
            else Values.get("final_destination")
        )
        if not isinstance(Locator, (str, FilePath)):
            raise ValueError("Measured part streams require a final destination")
        Document = RestorePart(Document, str(Locator), Values)
    Output = Registry.WriteDocument(
        Document, Target, FormatId=Writer.info.FormatId, WriteOpts=WriteOpts
    )
    return ConversionResult(
        Document, Output, ResolveFormat(Document, Reader), Output.AdapterName
    )
