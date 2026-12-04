from hashlib import sha256 as ShaDigest
from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark as CaseMark


# preparation must freeze distinct research inputs without running the native application
@CaseMark.parametrize("SplitName,CaseCount", (("discovery", 48), ("holdout", 16)))
def CheckReference(TmpPath: FilePath, SplitName: str, CaseCount: int) -> None:
    SourceRoot = FilePath(__file__).resolve().parents[5]
    ScriptPath = (
        SourceRoot
        / "re/automation/CaptureTools/Catalogue/SolidWorks/Reference/RunReference.py"
    )
    OutputPath = TmpPath / "Capture"
    Prepared = RunProcess(
        [
            PythonExe,
            str(ScriptPath),
            "prepare",
            "--output",
            str(OutputPath),
            "--split",
            SplitName,
        ],
        cwd=SourceRoot,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Prepared.returncode == 0, Prepared.stdout + Prepared.stderr
    Summary = DecodeJson(Prepared.stdout)
    assert Summary["cases"] == CaseCount and Summary["native_executed"] is False
    ManifestPath = OutputPath / "ReferenceManifest.json"
    Manifest = DecodeJson(ManifestPath.read_bytes())
    Frozen = DecodeJson((OutputPath / "FrozenExpectations.json").read_bytes())
    Receipt = DecodeJson((OutputPath / "SourceReceipt.json").read_bytes())
    assert (
        Receipt["manifest_sha256"] == ShaDigest(ManifestPath.read_bytes()).hexdigest()
    )
    assert Receipt == {
        FieldName: Value
        for FieldName, Value in Frozen.items()
        if FieldName != "expectations"
    }
    for SourcePin in Receipt["source_pins"]:
        SourcePath = SourceRoot / SourcePin["path"]
        assert SourcePin["sha256"] == ShaDigest(SourcePath.read_bytes()).hexdigest()
        assert SourcePin["size_bytes"] == SourcePath.stat().st_size
    assert len(Manifest["cases"]) == CaseCount
    assert len({Entry["recipe"] for Entry in Manifest["cases"]}) == 16
    assert all(Entry["split"] == SplitName for Entry in Manifest["cases"])
    assert all(
        Entry["edit"]["value"] != Entry["parameters"][Entry["edit"]["parameter"]]
        for Entry in Manifest["cases"]
    )
    assert {Entry["id"] for Entry in Manifest["cases"]} == set(Frozen["expectations"])
    assert not list(OutputPath.rglob("*.SLDPRT"))
