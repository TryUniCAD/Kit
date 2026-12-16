from struct import pack as PackValue

from pytest import mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from tests.Convert.Api.ApiTestPaths import KRootPath

# the existing native revolve provides a local point pair and a metre scalar
KRevolvePart = (
    KRootPath
    / "re/automation/PairedCaptures/P05/solidworks-c3d4361662e0/P05-solidworks-baseline-a.SLDPRT"
)


# the edited archive keeps the original display and varies the independent geometric evidence
def BuildLenCase(Change: str, Edited: float) -> tuple[bytes, str | None]:
    Source = KRevolvePart.read_bytes()
    Original = OpenDocument(KRevolvePart, strict=True, include_brep=False)
    (Height,) = tuple(
        Value for Value in Original.parameters if Value.name == "height_mm"
    )
    (Sketch,) = Original.sketches
    assert Height.provenance is not None and Sketch.provenance is not None
    (Scalar,) = Height.provenance.spans
    (Owner,) = Sketch.provenance.spans
    assert Scalar.stream == Owner.stream
    Streams = SldprtArchive.from_bytes(Source).streams
    Stream = bytearray(Streams[Scalar.stream])
    assert Stream[Scalar.offset : Scalar.offset + 8] == PackValue("<d", 0.012)
    Stream[Scalar.offset : Scalar.offset + 8] = PackValue("<d", Edited)
    if Change != "scalar_only":
        EndValue = Owner.offset + Owner.length
        Owned = Stream[Owner.offset : EndValue]
        assert Owned.count(PackValue("<d", -0.012)) >= 2
        Stream[Owner.offset : EndValue] = Owned.replace(
            PackValue("<d", -0.012), PackValue("<d", -Edited)
        )
    if Change == "foreign_point":
        Stream[Scalar.offset + 58 : Scalar.offset + 60] = PackValue("<H", 0x7FFF)
    Streams[Scalar.stream] = bytes(Stream)
    return BuildSldprt(Streams, Template=Source), Height.owner_id


# the strict public reader only restores precision when the owned point coordinates corroborate it
@TestMark.parametrize(
    "Change", ("consistent", "scalar_only", "foreign_point", "display_mismatch")
)
def TestRevolveLen(Change: str) -> None:
    Edited = 0.01202 if Change == "display_mismatch" else 0.0120035
    Candidate, OwnerId = BuildLenCase(Change, Edited)
    Document = OpenDocument(
        Candidate,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=False,
    )
    (Result,) = tuple(
        Value for Value in Document.parameters if Value.name == "height_mm"
    )
    if Change == "consistent":
        assert Result.value.value == 12.0035
        assert Result.attributes["native_value"] == 0.0120035
    else:
        assert Result.value.value == 12.0
        assert Result.attributes["native_role"] == "unresolved"
        assert Result.attributes["native_value"] != Edited
    assert Result.owner_id == OwnerId
