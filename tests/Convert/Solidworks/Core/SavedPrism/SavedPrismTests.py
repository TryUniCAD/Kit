from pytest import mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartitionStream
from tests.Convert.Api.ApiTestPaths import KRootPath


# foreign saved geometry must remain unbound even when the optional body match attribute is absent
@TestMark.parametrize("CaseName", ("Run01", "Run10"))
def CheckStaleSaved(CaseName: str) -> None:
    FixturePath = KRootPath / "re/solidworks/measurements/2026/SavedEditRepair/Fixtures"
    SourceBytes = (FixturePath / (CaseName + ".SLDPRT")).read_bytes()
    OtherName = "Run10" if CaseName == "Run01" else "Run01"
    OtherBytes = (FixturePath / (OtherName + ".SLDPRT")).read_bytes()
    Archive = SldprtArchive.from_bytes(SourceBytes)
    OtherArchive = SldprtArchive.from_bytes(OtherBytes)
    Changed = BuildSldprt(
        {**Archive.streams, KPartitionStream: OtherArchive.require(KPartitionStream)},
        Template=SourceBytes,
        FileId=Archive.file_id,
        FormatVersion=Archive.format_version,
    )
    Document = OpenDocument(
        Changed, source_format="solidworks.sldprt", strict=True, include_brep=True
    )
    assert len(Document.bodies) == 1
    assert Document.bodies[0].topology.volume is None
