from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as TestMark, raises as RaisesError

from convert import extract_brep as ExtractBrep, open_document as OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KeywordsStream, KPartFormatId
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Records.RecordTopology import TopologyCounts
from tests.Convert.Solidworks.JoinedBoss.JoinedUnitsTests import WithMetres
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import MakeJoinedDoc
from tests.Convert.Solidworks.JoinedSolids.JoinedView import (
    AssertHistory,
    AssertMeasures,
    AssertShell,
    KPlate,
    KRaised,
)


# generated archives isolate the public reader from the writer graph and any stored geometry
def JoinedBytes(Metres: bool = False) -> bytes:
    Model = MakeJoinedDoc("RaisedPair", KPlate, KRaised)
    if Metres:
        Model = WithMetres(Model, 0.00637)
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\RaisedPair.SLDPRT"}
    )
    return PrepareJoined(Model, BytesIO(), 1795164617, Settings).BytesValue


# both read modes must preserve the authored history across json while only full reads derive a solid
@TestMark.parametrize("Metres", (False, True))
@TestMark.parametrize("IncludeBrep", (False, True))
def TestJoinedRead(Metres: bool, IncludeBrep: bool) -> None:
    Payload = JoinedBytes(Metres)
    Document = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    Restored = CadDocument.from_json(Document.to_json())
    assert Document == Restored
    assert Restored.validate() == () and not Restored.brep_payloads
    AssertHistory(Restored, 0.00637 if Metres else KPlate[4] * 0.001)
    (Result,) = Restored.bodies
    if IncludeBrep:
        assert Restored.brep is not None
        AssertShell(Restored.brep, Result)
        AssertMeasures(Result)
    else:
        assert Restored.brep is None and Result.topology == TopologyCounts()
        assert "solidworks.body_centroid_mm" not in Result.attributes


# the solved boundary cannot be exported as a native partition absent from the source
def TestJoinedRaw(TmpPath: FilePath) -> None:
    with RaisesError(SldprtFormatError, match="Parasolid"):
        _ = ExtractBrep(JoinedBytes(), TmpPath, source_format=KPartFormatId)
    assert not tuple(TmpPath.iterdir())


# even well formed keywords must agree with the resolved owner before either read mode trusts the join
@TestMark.parametrize("IncludeBrep", (False, True))
def TestJoinedKeys(IncludeBrep: bool) -> None:
    Payload = JoinedBytes()
    Streams = dict(SldprtArchive.from_bytes(Payload).streams)
    Original = Streams[KeywordsStream]
    Streams[KeywordsStream] = Original.replace(b"SeedBoss", b"FakeBoss")
    assert Original != Streams[KeywordsStream]
    Changed = BuildSldprt(Streams, Template=Payload)
    with RaisesError(SldprtFormatError, match="Generated joined boss"):
        _ = OpenDocument(Changed, source_format=KPartFormatId, include_brep=IncludeBrep)
    Partial = OpenDocument(
        Changed, source_format=KPartFormatId, include_brep=IncludeBrep, strict=False
    )
    assert "sldprt.joined_unresolved" in {Issue.code for Issue in Partial.diagnostics}
    assert Partial.brep is None and not Partial.brep_payloads
    assert not Partial.bodies and not Partial.parameters and not Partial.sketches
    assert Partial.feature_timeline
    for Order, Feature in enumerate(Partial.feature_timeline):
        assert Feature.id.startswith("sldprt:feature:") and Feature.order == Order
        assert Feature.kind == FeatureKind.KNative and Feature.definition is None
        assert not Feature.OutputBodyIds
    assert Partial.validate() == ()
    assert CadDocument.from_json(Partial.to_json()) == Partial
