from hashlib import sha256 as HashBytes

from pytest import mark as TestMark, raises as Raises

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Config.CutConfig import ReadCutConfig
from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Resolved.Cut.CutLinks import ReadCutLinks
from convert.adapters.solidworks.Resolved.Cut.CutProof import ReadCutProof
from interchange.Enums.EnumFeatures import BooleanOp
from tests.Convert.Api.ApiTestPaths import KRootPath
from tests.Convert.Integration.Solidworks.CutHistory.CutHistoryDamage import (
    MakeCutDamage,
)

# the published native control already carries both closed operations and their measured ownership
KNativePart = (
    KRootPath
    / "re/automation/PairedCaptures/P04/solidworks-c1986308375a/P04-solidworks-baseline-a.SLDPRT"
)


# a contradictory complete archive must preserve native custody without inventing a first body creation
@TestMark.parametrize("DamageKind", ("order", "body_owner", "profile_dependency"))
def TestCutHistory(DamageKind: str) -> None:
    Source = KNativePart.read_bytes()
    assert (
        HashBytes(Source).hexdigest()
        == "c1986308375aaf68ebac6f8de61e70a47b9b33535c94271bab2e4bd00504c59d"
    )
    Candidate = MakeCutDamage(Source, DamageKind)
    Archive = SldprtArchive.from_bytes(Candidate)
    with Raises(ArchiveError):
        Config = ReadCutConfig(Archive.require("Contents/Config-0"), 19000)
        Links = ReadCutLinks(
            Archive.require("Contents/Config-0-ResolvedFeatures"), Config
        )
        _ = ReadCutProof(Links, Config)
    Model = NativePartModel(Archive, None)
    assert Model.cut_source is None
    assert not any(Operation.creates_base_body for Operation in Model.operations)
    Document = OpenDocument(
        Candidate, source_format="solidworks.sldprt", strict=True, include_brep=False
    )
    assert Document.source.sha256 == HashBytes(Candidate).hexdigest()
    assert all(
        Feature.operation != BooleanOp.KCreate
        for Feature in Document.feature_timeline
        if Feature.name == "BlindBoss"
    )
