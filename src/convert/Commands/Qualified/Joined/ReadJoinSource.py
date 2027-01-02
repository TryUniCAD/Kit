from dataclasses import replace as ReplaceValue
from hashlib import sha256 as HashBytes

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KComponentTreeStream,
    KitDocStream,
    KPartFormatId,
)
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey, ValidateSource
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.api.ApiOpen import OpenDocument
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# the semantic digest excludes wrapper fields so the entire public read must match before editing
def ReadJoinSource(Document: CadDocument) -> tuple[CadDocument, SldprtArchive]:
    Payload = Document.metadata.get(KSourceBytesKey)
    if (
        not IsColdRead(Document)
        or type(Document.source.path) is not str
        or type(Payload) is not bytes
        or HashBytes(Payload).hexdigest() != Document.source.sha256
        or Document.assembly is not None
        or Document.diagnostics
    ):
        raise ValueError("joined edits require a complete retained native part")
    Archive = SldprtArchive.from_bytes(Payload)
    if (
        Archive.get(KComponentTreeStream) is not None
        or Archive.get(KitDocStream) is not None
    ):
        raise ValueError("joined edits require a standalone native part")
    ValidateSource(Document.source.path, False)
    Fresh = OpenDocument(
        Payload, SourceFormat=KPartFormatId, IncludeBrep=Document.brep is not None
    )
    Origin = ReplaceValue(Fresh.source, path=Document.source.path)
    Expected = ReplaceValue(Fresh, source=Origin)
    if Document != Expected or ToJson(Document, IndentSize=None) != ToJson(
        Expected, IndentSize=None
    ):
        raise ValueError("joined edit input differs from its retained native part")
    return Expected, Archive
