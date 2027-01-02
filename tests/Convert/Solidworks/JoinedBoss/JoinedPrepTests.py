from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import mark as TestMark

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeader
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KeywordsStream,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.JoinedBoss.JoinedGraph import AssertJoined
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import (
    KStockBounds,
    MakeJoinedDoc,
)

# the complete candidate must include the same independent metadata streams as ordinary generated parts
KJoinStreams = (
    "Header2",
    "Contents/Config-0-ModelHeader",
    "Contents/Config-0",
    "Contents/CMgr",
    "Contents/CMgrHdr2",
    KResolvedFeaturesStream,
    "Contents/Definition",
    "_MO_VERSION_19000/Biography",
    "_MO_VERSION_19000/History",
    KeywordsStream,
)


# moving both footprints and varying each depth keeps the design independent of any saved plate or seed
@TestMark.parametrize(
    ("NameValue", "Plate", "Raised"),
    (
        ("JoinOrigin", (0, 0, 46, 28, 4), (7, 5, 23, 16, 11)),
        ("JoinShift", (-14.25, -9.5, 32, 24, 6.25), (0, 0, 21.75, 12, 14.5)),
        ("JoinOffset", (9, -61, 71.5, -12, 10.5), (21, -48, 37, -31.5, 16.75)),
    ),
)
def TestJoinedPart(NameValue: str, Plate: KStockBounds, Raised: KStockBounds) -> None:
    Model = MakeJoinedDoc(NameValue, Plate, Raised)
    assert Model.validate() == ()
    Restored = CadDocument.from_json(Model.to_json())
    Reordered = ReplaceValue(
        Restored, parameters=Restored.parameters[::-1], sketches=Restored.sketches[::-1]
    )
    Destination = rf"C:\KitSdkCandidates\{NameValue}.SLDPRT"
    Settings = WriteOptions(values={"final_destination": Destination})
    WrittenAt = 1795164617
    Target = BytesIO()
    Candidate = PrepareJoined(Model, Target, WrittenAt, Settings)
    Repeated = PrepareJoined(Reordered, Target, WrittenAt, Settings)
    assert Target.getvalue() == b""
    Archive = SldprtArchive.from_bytes(Candidate.BytesValue)
    assert tuple(Archive.streams) == KJoinStreams
    assert Archive.streams == Candidate.StreamsValue == Repeated.StreamsValue
    assert Repeated.BytesValue == Candidate.BytesValue
    assert all(Archive.streams.values())
    for Stream in KJoinStreams[:2]:
        Owner = ReadHeader(Archive.require(Stream), 19000).SelfFile
        assert (Owner.NameValue, Owner.PathValue) == (NameValue, Destination)
    AssertJoined(Archive, Plate, Raised, WrittenAt)
