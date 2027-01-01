from __future__ import annotations

from typing import Mapping as TypeMap

from convert.adapters.base.ContractTypes import (
    KSourceType as Source,
    KTargetType as Destination,
)
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.ApiContext import KConvertEngine
from convert.api.ApiValues import BuildWriteVals
from convert.engine.EngineResult import ConversionResult as ConvertResult


# public conversion keeps independent adapters separated by one neutral document boundary
def ConvertFile(
    SourceData: Source,
    TargetData: Destination,
    *,
    SourceFormat: str | None = None,
    DestFormat: str | None = None,
    Configuration: str | None = None,
    IncludeBrep: bool = True,
    IncludeTess: bool = True,
    StrictMode: bool = True,
    Overwrite: bool = False,
    AllowCarrier: bool = True,
    WriteValues: TypeMap[str, object] | None = None,
) -> ConvertResult:
    ReadOpts = ReadOptions(
        configuration=Configuration,
        include_brep=IncludeBrep,
        include_tessellation=IncludeTess,
        strict=StrictMode,
    )
    WriteOpts = WriteOptions(
        configuration=Configuration,
        overwrite=Overwrite,
        validate=True,
        values=BuildWriteVals(WriteValues, AllowCarrier),
    )
    if KPartMeasureOpt in WriteOpts.values:
        from convert.api.ConvertMeasured import ConvertMeasured
        from convert.api.MeasureTarget import MeasureTarget

        Writer = MeasureTarget(TargetData, DestFormat)
        if Writer is not None:
            return ConvertMeasured(
                SourceData, TargetData, SourceFormat, Writer, ReadOpts, WriteOpts
            )
    return KConvertEngine.convert(
        SourceData,
        TargetData,
        source_format=SourceFormat,
        destination_format=DestFormat,
        read_options=ReadOpts,
        write_options=WriteOpts,
    )
