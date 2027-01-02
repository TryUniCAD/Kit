from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.base.WriteResult import WriteResult
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.registry.ThroughProof import KThroughProof
from convert.Commands.Qualified.ProjectMeasured import ProjectMeasured
from interchange.document.Models.DocumentModel import CadDocument


# a measured through cut has no fixed depth so its exact proof must reach both json write guards
def PublishPart(
    Document: CadDocument,
    Target: KTargetType,
    Writer: CadWriterAdapter,
    Options: WriteOptions,
) -> tuple[CadDocument, WriteResult]:
    from convert.api.ApiContext import GetRegistry

    Projected = ProjectMeasured(Document, Target, Writer, Options)
    Proven = (Projected, Writer) if type(Writer) is JsonAdapter else None
    Previous = KThroughProof.set(Proven)
    try:
        Result = GetRegistry().WriteDocument(
            Projected, Target, FormatId=Writer.info.FormatId, WriteOpts=Options
        )
        return Projected, Result
    finally:
        KThroughProof.reset(Previous)
