from hashlib import sha256 as HashBytes
from struct import pack_into as PackInto

from pytest import mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Archive import ReadTag
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Resolved.RectanglePart import ReadRectPart
from tests.Convert.Api.ApiTestPaths import KRootPath

# immutable independently measured native history exposes complete cap and end mode ownership
KNativePart = (
    KRootPath
    / "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT"
)


# conflicting cap identities must not establish a closed extrusion merely because each local value is known
@TestMark.parametrize(
    "DamageKind", ("duplicate_caps", "swapped_caps", "wrong_end_mode")
)
def TestModeGuard(DamageKind: str) -> None:
    Source = KNativePart.read_bytes()
    assert (
        HashBytes(Source).hexdigest()
        == "db1390476325f5817e6f80fb4067a3c6df5cc063315604c133ccbeaafdeac357"
    )
    Archive = SldprtArchive.from_bytes(Source)
    Streams = Archive.streams
    MemberName = "Contents/Config-0-ResolvedFeatures"
    Native = ReadRectPart(
        Streams["Contents/Config-0"],
        Streams[MemberName],
        19000,
        HeaderData=Streams["Contents/Config-0-ModelHeader"],
    )
    assert Native.Boss is not None
    Changed = bytearray(Streams[MemberName])
    CapRows = Native.Boss["choosers"]["caps"]
    if DamageKind == "wrong_end_mode":
        StartOffset = Native.Boss["end_specification"]["offset"]
        PackInto(
            "<i",
            Changed,
            StartOffset + ReadTag(bytes(Changed), StartOffset).size + 2,
            0,
        )
    else:
        PackInto("<i", Changed, CapRows[0]["primary"]["end"] - 8, 1)
        if DamageKind == "swapped_caps":
            PackInto("<i", Changed, CapRows[1]["primary"]["end"] - 8, 0)
    Streams[MemberName] = bytes(Changed)
    Candidate = BuildSldprt(Streams, Template=Source)
    Reopened = SldprtArchive.from_bytes(Candidate)
    assert Reopened.streams == Streams
    Parsed = ReadRectPart(
        Streams["Contents/Config-0"],
        Streams[MemberName],
        19000,
        HeaderData=Streams["Contents/Config-0-ModelHeader"],
    )
    assert Parsed.Boss is None and not Parsed.IsTerminalBaseBoss
    Document = OpenDocument(
        Candidate, source_format="solidworks.sldprt", strict=True, include_brep=False
    )
    assert Document.source.sha256 == HashBytes(Candidate).hexdigest()
