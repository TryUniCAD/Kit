from collections.abc import Mapping
from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath

from convert.adapters.solidworks.Assembly.Assembly import (
    NativeAsm,
    NativeAssemblyDefinition,
)
from convert.adapters.solidworks.Assembly.ReadSavedRoot import ReadSavedRoot
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KAsmFormatId
from interchange.document.Models.DocumentModel import CadDocument


# an unresolved selected document must never fall back to a later revision at the same path
def LinkedArchive(
    Target: NativeAssemblyDefinition,
    Resolved: FilePath,
    Linked: Mapping[int, CadDocument],
    SourceKey: str,
) -> SldprtArchive:
    Document = Linked.get(Target.object_id)
    if (
        Document is None
        or Document.assembly is None
        or Document.source.format_id != KAsmFormatId
    ):
        raise SldprtFormatError(
            "nested assembly source did not resolve to a linked assembly"
        )
    Payload = Document.metadata.get(SourceKey)
    if (
        type(Payload) is not bytes
        or HashBytes(Payload).hexdigest() != Document.source.sha256
    ):
        raise SldprtFormatError(
            "nested assembly source does not match the linked revision"
        )
    return SldprtArchive.from_bytes(Payload, Resolved)


# deferred loading can read a sibling for its mates but both paths must establish the same requested root
def ReadMateSource(
    Target: NativeAssemblyDefinition,
    Resolved: FilePath,
    Linked: Mapping[int, CadDocument] | None,
    SourceKey: str,
) -> tuple[NativeAsm, SldprtArchive]:
    Archive = (
        SldprtArchive.open(Resolved)
        if Linked is None
        else LinkedArchive(Target, Resolved, Linked, SourceKey)
    )
    return ReadSavedRoot(Archive, Target.configuration_name, IncludeTess=False), Archive
