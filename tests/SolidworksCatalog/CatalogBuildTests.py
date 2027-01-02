from gzip import open as OpenGzip
from json import loads as LoadJson
from pathlib import Path as FilePath
from sqlite3 import connect as OpenSqlite

from pytest import mark as TestMark

from tests.SolidworksCatalog.BuildSaved import BuildSaved
from tests.SolidworksCatalog.RunCatalog import RunCatalog


# independent process regeneration must preserve every saved record and artifact digest
def CheckBuildFlow(TmpPath: FilePath) -> None:
    OutputPath = TmpPath / "Fresh"
    Result = BuildSaved(OutputPath)
    assert Result.returncode == 0, Result.stderr
    Verified = RunCatalog("VerifyCatalog.py", str(OutputPath))
    assert Verified.returncode == 0, Verified.stderr
    SavedRoot = (
        FilePath(__file__).resolve().parents[2]
        / "re"
        / "solidworks"
        / "PlannerCatalog"
        / "Data"
    )
    FreshData = LoadJson((OutputPath / "Manifest.json").read_text())
    SavedData = LoadJson((SavedRoot / "Manifest.json").read_text())
    for FieldName in ("counts", "content_sha256", "source_sha256", "csv_exports"):
        assert FreshData[FieldName] == SavedData[FieldName]
    for FileName in FreshData["csv_exports"]:
        assert (OutputPath / FileName).read_bytes() == (
            SavedRoot / FileName
        ).read_bytes()
    with OpenSqlite(
        (OutputPath / "Catalog.sqlite").as_uri() + "?mode=ro", uri=True
    ) as Database:
        assert Database.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert not Database.execute("PRAGMA foreign_key_check").fetchall()
        assert Database.execute(
            "SELECT COUNT(*) FROM items WHERE authoring_status != 'unverified' OR decoding_status != 'unverified' OR writing_status != 'unverified' OR verification_status != 'unverified'"
        ).fetchone() == (0,)


# fresh collector json must remain compatible with the compressed saved research source
def TestPlainInput(TmpPath: FilePath) -> None:
    CatalogRoot = (
        FilePath(__file__).resolve().parents[2] / "re/solidworks/PlannerCatalog"
    )
    SourcePath = TmpPath / "ApiSnapshot.json"
    with OpenGzip(CatalogRoot / "Sources/ApiSnapshot.json.gz", "rb") as Stream:
        Content = Stream.read()
    WrittenBytes = SourcePath.write_bytes(Content)
    assert WrittenBytes == len(Content)
    OutputPath = TmpPath / "Plain"
    Result = RunCatalog(
        "BuildCatalog.py",
        "--api-snapshot",
        str(SourcePath),
        "--feature-plan",
        str(CatalogRoot / "Sources/FeaturePlan.json"),
        "--output",
        str(OutputPath),
    )
    assert Result.returncode == 0, Result.stderr
    FreshData = LoadJson((OutputPath / "Manifest.json").read_text())
    SavedData = LoadJson((CatalogRoot / "Data/Manifest.json").read_text())
    for FieldName in ("counts", "content_sha256", "source_sha256", "csv_exports"):
        assert FreshData[FieldName] == SavedData[FieldName]
    Verified = RunCatalog("VerifyCatalog.py", str(OutputPath))
    assert Verified.returncode == 0, Verified.stderr


# compressed inputs must retain size and framing checks before any catalogue is published
@TestMark.parametrize("CaseName", ("truncated", "oversized"))
def TestGzipRefusal(TmpPath: FilePath, CaseName: str) -> None:
    CatalogRoot = (
        FilePath(__file__).resolve().parents[2] / "re/solidworks/PlannerCatalog"
    )
    SourcePath = TmpPath / "Invalid.json.gz"
    if CaseName == "truncated":
        WrittenBytes = SourcePath.write_bytes(b"\x1f\x8b")
        assert WrittenBytes == 2
    else:
        with OpenGzip(SourcePath, "wb") as Stream:
            for ChunkIndex in range(129):
                WrittenBytes = Stream.write(b" " * (1024 * 1024))
                assert WrittenBytes == 1024 * 1024
                assert Stream.tell() == (ChunkIndex + 1) * 1024 * 1024
    OutputPath = TmpPath / "Rejected"
    Result = RunCatalog(
        "BuildCatalog.py",
        "--api-snapshot",
        str(SourcePath),
        "--feature-plan",
        str(CatalogRoot / "Sources/FeaturePlan.json"),
        "--output",
        str(OutputPath),
    )
    assert Result.returncode != 0
    assert not OutputPath.exists()
    if CaseName == "oversized":
        assert "Missing or oversized metadata input" in Result.stderr
