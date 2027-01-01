from collections import Counter
from collections.abc import Iterator
from pathlib import Path as FilePath

from convert.adapters.solidworks.Assembly.Assembly import NativeAssemblyDefinition
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument, ComponentDoc


# existing single selection assemblies require their original case insensitive document order
def SourceOrder(Source: FilePath) -> str:
    return str(Source).casefold()


# different configurations of one part can own different bodies while repeated requests share a document
def PartSelections(
    BySource: dict[FilePath, list[NativeAssemblyDefinition]],
) -> Iterator[tuple[FilePath, list[NativeAssemblyDefinition]]]:
    for Source in sorted(BySource, key=SourceOrder):
        Groups: dict[str | None, list[NativeAssemblyDefinition]] = {}
        for Definition in BySource[Source]:
            Selection = (
                Definition.configuration_name
                if Definition.document_type == "PART"
                else None
            )
            Groups.setdefault(Selection, []).append(Definition)
        for Members in Groups.values():
            yield Source, Members


# the selected child must describe the requested part and every view must come from the same revision
def CheckPartLink(
    Document: CadDocument,
    Definition: NativeAssemblyDefinition,
    Source: FilePath,
    Digests: dict[FilePath, str],
) -> None:
    if Definition.document_type != "PART":
        return
    if Document.source.format_id != KPartFormatId or Document.assembly is not None:
        raise SldprtFormatError("assembly part reference did not resolve to a part")
    Requested = Definition.configuration_name
    Active = tuple(Entry.name for Entry in Document.configurations if Entry.active)
    if Requested and Active != (Requested,):
        raise SldprtFormatError(
            f"linked part configuration {Requested!r} is not uniquely active"
        )
    Digest = Document.source.sha256
    if Digests.setdefault(Source, Digest) != Digest:
        raise SldprtFormatError("linked part changed between configuration reads")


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
