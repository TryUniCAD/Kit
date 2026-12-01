from re import sub as ReplaceText
from xml.etree.ElementTree import fromstring as ParseXml

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from tests.Convert.Api.ApiTestPaths import KRootPath
from tests.Convert.Solidworks.Core.ConstrainedBossBrep.SourceOrderFixture import (
    ReadBossPart,
    SourceFixture,
)

# the vendor save and generated source order part have independent save clocks
KVendorPart = (
    KRootPath
    / "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT"
)

# a separate summary owner provides save history independently of literal text values
KSummaryMember = "docProps/core.xml"

# the bounded unsupported property path exposes only qualified save provenance
KSummaryProof = "solidworks.summary_save_provenance"


# both sdk modes preserve the independently parsed source clocks and save identity
def TestSaveSummary() -> None:
    Candidate, _ = SourceFixture()
    for FileData in (KVendorPart.read_bytes(), Candidate):
        Archive = SldprtArchive.from_bytes(FileData)
        PropsData = ParseXml(Archive.require(KSummaryMember))
        Expected = dict(
            zip(
                ("last_modified_by", "created_utc", "modified_utc"),
                (ChildValue.text for ChildValue in PropsData),
                strict=True,
            )
        )
        for IncludeBrep in (True, False):
            Document = ReadBossPart(FileData, IncludeBrep=IncludeBrep)
            assert Document.metadata[KSummaryProof] == Expected
            assert "document_summary" not in Document.metadata
            assert any(
                ItemValue.code == "solidworks.part_text_properties_unavailable"
                for ItemValue in Document.diagnostics
            )


# an invalid clock withholds the optional proof without changing inspected geometry
def TestBadClock() -> None:
    Candidate, _ = SourceFixture()
    Archive = SldprtArchive.from_bytes(Candidate)
    PropsData = ReplaceText(
        rb"(<dcterms:created>)[^<]+(</dcterms:created>)",
        rb"\g<1>2026-02-29T11:00:00Z\g<2>",
        Archive.require(KSummaryMember),
        count=1,
    )
    assert PropsData != Archive.require(KSummaryMember)
    Changed = BuildSldprt(
        {**Archive.streams, KSummaryMember: PropsData},
        Template=Candidate,
    )
    Reference = ReadBossPart(Candidate)
    Document = ReadBossPart(Changed)
    assert KSummaryProof not in Document.metadata
    assert Document.brep == Reference.brep and Document.bodies == Reference.bodies
    assert Document.diagnostics == Reference.diagnostics
