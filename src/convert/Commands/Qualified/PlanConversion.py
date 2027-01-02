from pathlib import Path as FilePath

from convert.api.ApiContext import GetRegistry
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.RestorePart import RestorePart
from convert.Commands.CheckPortable import CheckPortable
from convert.Commands.NativeMeasVals import NativeMeasVals
from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from interchange.document.Models.DocumentModel import CadDocument


# only the real measured part and json adapters can delegate geometry qualification to exact native regeneration
def PlanConversion(
    Document: CadDocument,
    Reader: object,
    Writer: CadWriterAdapter,
    Source: FilePath,
    Target: FilePath,
    Receipt: FilePath | None,
) -> tuple[CadDocument, dict[str, object]]:
    IsPartWriter = type(Writer) is SldprtWriter
    IsProjection = (
        type(Reader) is SldprtAdapter
        and type(Writer) is JsonAdapter
        and Receipt is not None
        and type(GetRegistry().GetWriter(KPartFormatId)) is SldprtWriter
    )
    IsRestore = (
        type(Reader) is JsonAdapter
        and IsPartWriter
        and KPartLocator in Document.metadata
    )
    if (
        IsProjection or IsRestore
    ) and Source.expanduser().resolve() == Target.expanduser().resolve():
        raise ValueError(
            "Measured part interchange requires separate input and output paths"
        )
    if IsProjection:
        if not IsColdRead(Document):
            raise ValueError("Measured part JSON requires a complete native part read")
        return Document, NativeMeasVals(Receipt, Target, KPartFormatId)
    CheckPortable(Document, WriterQualifiedPart=IsPartWriter)
    Values = NativeMeasVals(Receipt, Target, Writer.info.FormatId)
    if IsRestore:
        Document = RestorePart(Document, str(Target.expanduser().resolve()), Values)
    return Document, Values
