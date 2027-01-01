from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.base.WriteResult import WriteResult
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from interchange.document.Models.DocumentModel import CadDocument


# only the two measured document transitions need projection before ordinary writer selection
def WriteMeasured(
    Document: CadDocument,
    Target: KTargetType,
    DestFormat: str | None,
    Options: WriteOptions,
) -> WriteResult | None:
    if KPartMeasureOpt not in Options.values:
        return None
    IsNative = IsColdRead(Document)
    IsEditable = KPartLocator in Document.metadata
    if not (IsNative or IsEditable):
        return None
    from convert.api.ApiContext import GetRegistry
    from convert.Commands.Qualified.MeasureTarget import MeasureTarget
    from convert.Commands.Qualified.ProjectMeasured import ProjectMeasured

    Writer = MeasureTarget(Target, DestFormat, Options)
    if Writer is None:
        return None
    IsExport = type(Writer) is JsonAdapter and IsNative
    IsRestore = type(Writer) is SldprtWriter and IsEditable
    if not (IsExport or IsRestore):
        return None
    Projected = ProjectMeasured(Document, Target, Writer, Options)
    return GetRegistry().WriteDocument(
        Projected, Target, FormatId=Writer.info.FormatId, WriteOpts=Options
    )
