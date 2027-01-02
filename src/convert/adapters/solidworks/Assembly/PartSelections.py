from collections import Counter
from collections.abc import Iterator
from pathlib import Path as FilePath

from convert.adapters.solidworks.Assembly.Assembly import NativeAssemblyDefinition
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from convert.adapters.solidworks.Container.Format import KAsmFormatId, KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument, ComponentDoc


# existing single selection assemblies require their original case insensitive document order
def SourceOrder(Source: FilePath) -> str:
    return str(Source).casefold()


# selecting one component configuration must never satisfy a different request for the same source
def PartSelections(
    BySource: dict[FilePath, list[NativeAssemblyDefinition]],
) -> Iterator[tuple[FilePath, list[NativeAssemblyDefinition]]]:
    for Source in sorted(BySource, key=SourceOrder):
        Groups: dict[tuple[str, str], list[NativeAssemblyDefinition]] = {}
        for Definition in BySource[Source]:
            Selection = (Definition.document_type, Definition.configuration_name)
            Groups.setdefault(Selection, []).append(Definition)
        for Members in Groups.values():
            yield Source, Members


# every selection must describe the requested component and every view must come from the same revision
def PartLinkMut(
    Document: CadDocument,
    Definition: NativeAssemblyDefinition,
    Source: FilePath,
    Digests: dict[FilePath, str],
) -> None:
    Requested = Definition.configuration_name
    if Definition.document_type == "ASSEMBLY":
        if Document.source.format_id != KAsmFormatId or Document.assembly is None:
            raise SldprtFormatError("assembly reference did not resolve to an assembly")
    elif Definition.document_type != "PART":
        return
    elif Document.source.format_id != KPartFormatId or Document.assembly is not None:
        raise SldprtFormatError("assembly part reference did not resolve to a part")
    KindName = Definition.document_type.lower()
    Active = tuple(Entry.name for Entry in Document.configurations if Entry.active)
    if Requested and Active != (Requested,):
        raise SldprtFormatError(
            f"linked {KindName} configuration {Requested!r} is not uniquely active"
        )
    Digest = Document.source.sha256
    if Digests.setdefault(Source, Digest) != Digest:
        raise SldprtFormatError(
            f"linked {KindName} changed between configuration reads"
        )


# identical source bytes can back different selections or paths without sharing a neutral document
def LinkSelections(
    Loaded: list[tuple[CadDocument, list[NativeAssemblyDefinition]]],
) -> tuple[tuple[ComponentDoc, ...], dict[int, str]]:
    Prefixes = Counter(Document.source.sha256[:20] for Document, _ in Loaded)
    Documents: list[ComponentDoc] = []
    DocIds: dict[int, str] = {}
    for Document, Members in Loaded:
        Prefix = Document.source.sha256[:20]
        DocId = f"sldasm:document:{Prefix}"
        if Prefixes[Prefix] > 1:
            FirstId = min(Entry.object_id for Entry in Members)
            DocId += f":definition:{FirstId}"
        Documents.append(ComponentDoc(DocId, Document))
        for Definition in Members:
            DocIds[Definition.object_id] = DocId
    return tuple(Documents), DocIds
