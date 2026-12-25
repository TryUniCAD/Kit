from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Adapter import KSourceFormatKey
from interchange.document.Models.DocumentModel import CadDocument


# recorded native custody selects a strict comparison before any source projection is trusted
def HasColdSource(Document: CadDocument) -> bool:
    return (
        Document.source.format_id == KPartFormatId
        and Document.source.container_version == "4"
        and Document.metadata.get(KSourceFormatKey) == KPartFormatId
    )


# native source identity requires exact regeneration even for a design only projection
def IsColdRead(Document: CadDocument) -> bool:
    return HasColdSource(Document)
