from dataclasses import replace as ReplaceValue

from pytest import mark as TestMark, raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KDisplayListsStream
from convert.adapters.solidworks.Core.Display import DecodeDisplay
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from interchange import (
    CadDocument,
    Capability,
    Mesh as MeshValue,
    frozen_mapping as FreezeMapping,
)
from interchange.document.Models.DocumentModel import AssemblyData
from tests.Convert.Solidworks.Assembly.MeshOwners.MeshCamInputs import (
    MakeMeshPair,
    MakeSlashPair,
    ReadCamSource,
)


# only the selected definition may use the mesh even when its label occurs more than once
def MeshOwner(Assembly: AssemblyData, MeshData: MeshValue) -> str:
    (Owner,) = (
        Entry.id for Entry in Assembly.definitions if Entry.mesh_ids == (MeshData.id,)
    )
    return Owner


# the same label must reach the exact path and local alias branches without redirecting native mates
def AssertCamPaths(
    Assembly: AssemblyData,
    Original: AssemblyData,
    Owners: tuple[str, str],
    Changed: str,
    Direct: bool,
) -> None:
    assert Assembly.mates == Original.mates
    assert Assembly.mate_entities == Original.mate_entities
    RootId = Assembly.root_definition_id
    Children = Assembly.children(RootId)
    assert Children[:2] == Original.children(RootId)
    First, Other = Children[2:]
    assert First.id != Other.id
    assert (
        First.attributes["native_feature_id"] != Other.attributes["native_feature_id"]
    )
    assert (First.definition_id, Other.definition_id) == Owners
    assert First.name == Other.name and First.reference_number == Other.reference_number
    Prefix, Parent = Changed.split("@")
    assert Prefix.casefold() == First.name.casefold()
    assert (Parent.casefold() == Assembly.definition(RootId).name.casefold()) == Direct


# a filtered or deferred read must never turn a display cache into evidence of a loaded source
def AssertCamRead(
    Document: CadDocument,
    Original: AssemblyData,
    Expected: tuple[MeshValue, ...],
    Include: bool,
    Deferred: bool,
) -> AssemblyData:
    Assembly = Document.assembly
    assert Assembly is not None and not Assembly.documents
    assert Document.validate() == ()
    assert Document.meshes == (Expected if Include else ())
    assert Document.metadata["assembly_mesh_count"] == len(Document.meshes)
    assert (Capability.KTessellation in Document.capabilities) == Include
    for Entry in Assembly.definitions:
        assert Entry.mesh_ids == tuple(
            MeshData.id
            for MeshData in Document.meshes
            if MeshOwner(Original, MeshData) == Entry.id
        )
        if Entry.id == Assembly.root_definition_id:
            continue
        assert not Entry.document_id and not Entry.source_sha256
        if Deferred:
            assert Entry.attributes["source_resolution"] == "deferred"
            assert "source_resolved" not in Entry.attributes
        else:
            assert Entry.attributes["source_resolved"] is False
    return Assembly


# strict source checks must consider cache ownership even when the caller suppresses returned triangles
def ReadPair(Payload: bytes, Include: bool, Missing: str) -> CadDocument:
    if Missing:
        with ExpectError(SldprtFormatError) as Failure:
            _ = OpenDocument(
                Payload,
                source_format="solidworks.sldasm",
                include_brep=False,
                include_tessellation=Include,
            )
        assert (
            str(Failure.value)
            == f"assembly component sources and tessellation are unavailable: {Missing}"
        )
    return OpenDocument(
        Payload,
        source_format="solidworks.sldasm",
        include_brep=False,
        include_tessellation=Include,
        strict=not Missing,
    )


# reversing conflicting owners exposes both falsely accepted caches and geometry assigned to the wrong part
@TestMark.parametrize("Direct", (True, False))
@TestMark.parametrize("Order", ("same", "first", "last"))
def TestMeshOwners(Direct: bool, Order: str) -> None:
    Source, Baseline = ReadCamSource()
    Original = Baseline.assembly
    assert Original is not None
    First, Other = Baseline.meshes
    Payload, Changed = MakeMeshPair(Source, First, Order, Direct)
    FirstId, OtherId = MeshOwner(Original, First), MeshOwner(Original, Other)
    Owners = {
        "same": (FirstId, FirstId),
        "first": (FirstId, OtherId),
        "last": (OtherId, FirstId),
    }
    Missing = "" if Order == "same" else Original.definition(FirstId).name
    Updated = ReplaceValue(
        First,
        attributes=FreezeMapping({**First.attributes, "occurrence_path": Changed}),
    )
    Expected = (Other,) if Missing else (Updated, Other)
    for Include in (True, False):
        Result = ReadPair(Payload, Include, Missing)
        Options = ReadOptions(
            include_brep=False,
            include_tessellation=Include,
            values={"resolve_components": False},
        )
        Deferred = SldprtAdapter().read(Payload, Options)
        for Document, Skipped in ((Result, False), (Deferred, True)):
            Assembly = AssertCamRead(Document, Original, Expected, Include, Skipped)
            AssertCamPaths(Assembly, Original, Owners[Order], Changed, Direct)
        assert CadDocument.from_json(Result.to_json()) == Result


# exact names containing a separator must split the records even when competing aliases invalidate the second mesh
@TestMark.parametrize("Contrast", ("unique", "same", "conflict", "alias"))
@TestMark.parametrize("Historical", (False, True))
@TestMark.parametrize("Local", ("A/B", "A@B"))
def TestMeshSlash(Contrast: str, Historical: bool, Local: str) -> None:
    Source, Baseline = ReadCamSource()
    Original = Baseline.assembly
    assert Original is not None
    First, Second = Baseline.meshes
    Payload, Changed = MakeSlashPair(Source, Second, Contrast, Historical, Local)
    Target = MeshOwner(Original, Second)
    Missing = (
        Original.definition(Target).name
        if Contrast in ("conflict", "alias") or ("@" in Local and Historical)
        else ""
    )
    Updated = ReplaceValue(
        Second,
        attributes=FreezeMapping({**Second.attributes, "occurrence_path": Changed}),
    )
    Expected = (First,) if Missing else (First, Updated)
    for Include in (True, False):
        Result = ReadPair(Payload, Include, Missing)
        Options = ReadOptions(
            include_brep=False,
            include_tessellation=Include,
            values={"resolve_components": False},
        )
        Deferred = SldprtAdapter().read(Payload, Options)
        _ = AssertCamRead(Deferred, Original, Expected, Include, True)
        Assembly = AssertCamRead(Result, Original, Expected, Include, False)
        assert Assembly.mates == Original.mates
        assert Assembly.mate_entities == Original.mate_entities
        RootId = Assembly.root_definition_id
        Added = Assembly.children(RootId)[2:]
        assert Added[0].definition_id == Target
        Actual = f"{Added[0].name}@{Assembly.definition(RootId).name}"
        assert (Changed != Actual) is Historical
        if Contrast == "alias":
            assert (
                Added[1].name == f"{Local.lower()}-1-1"
                and Added[1].definition_id != Target
            )
        assert CadDocument.from_json(Result.to_json()) == Result


# standalone display consumers have no assembly tree against which to expand nonstandard labels
@TestMark.parametrize("Local", ("A/B", "A@B"))
def TestBareDisplay(Local: str) -> None:
    Source, Baseline = ReadCamSource()
    First, Second = Baseline.meshes
    Payload, Changed = MakeSlashPair(Source, Second, "unique", True, Local)
    Display = SldprtArchive.from_bytes(Payload).streams[KDisplayListsStream]
    Plain = DecodeDisplay(Display)
    assert Plain == DecodeDisplay(Display, Expanded=frozenset())
    assert Plain[0].occurrence_path == First.attributes["occurrence_path"]
    assert (
        Plain[0].faces
        == DecodeDisplay(SldprtArchive.from_bytes(Source).streams[KDisplayListsStream])[
            0
        ].faces
    )
    Bound = DecodeDisplay(Display, Expanded=frozenset((Changed.casefold(),)))
    assert Bound == Plain and Bound[-1].occurrence_path == Changed


# changing both the component name and the caption must leave the preceding face group untouched
def TestStaleLabel() -> None:
    Source, Baseline = ReadCamSource()
    Original = Baseline.assembly
    assert Original is not None
    First, Second = Baseline.meshes
    Payload, _ = MakeSlashPair(Source, Second, "renamed", True, "A@B")
    Target = MeshOwner(Original, Second)
    Missing = Original.definition(Target).name
    Document = ReadPair(Payload, True, Missing)
    assert Document.meshes == (First,)
    Assembly = Document.assembly
    assert Assembly is not None
    assert not Assembly.definition(Target).mesh_ids
    assert CadDocument.from_json(Document.to_json()) == Document
