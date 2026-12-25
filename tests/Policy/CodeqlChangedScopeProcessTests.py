from typing import cast

import json as JsonTools
import os as OsTools
import shutil as FileTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

import pytest as Pytest


# every case runs the real enforcement process with a synthetic two file pull request result set
@Pytest.mark.parametrize(
    "CaseName",
    ("out-of-scope", "in-scope", "empty-list", "missing-list", "no-list"),
)
def CheckScope(TmpPath: Path, CaseName: str) -> None:
    RootPath = PrepareRoot(TmpPath)
    Targets = ["re/Other.cs", "src/Changed.py"]
    Sarif: dict[str, object] = {
        "runs": [
            {
                "tool": {"driver": {"rules": [{"id": "cs/fixture", "properties": {}}]}},
                "results": [
                    {
                        "ruleId": "cs/fixture",
                        "level": "warning",
                        "message": {"text": "Scope fixture"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": Target},
                                    "region": {"startLine": 1},
                                }
                            }
                        ],
                    }
                    for Target in Targets
                ],
            }
        ]
    }
    (TmpPath / "CodeqlResults").mkdir()
    _ = (TmpPath / "CodeqlResults/Result.sarif").write_text(JsonTools.dumps(Sarif))
    Environ = {**OsTools.environ, "PYTHONPATH": str(RootPath)}
    _ = Environ.pop("CODEQL_CHANGED_SCOPE", None)
    ListPath = TmpPath / "CodeqlChangedFiles.bin"
    if CaseName == "out-of-scope":
        _ = ListPath.write_bytes(b"docs/Unrelated.md\0")
    elif CaseName == "in-scope":
        _ = ListPath.write_bytes(b"src/Changed.py\0docs/Unrelated.md\0")
    elif CaseName == "empty-list":
        _ = ListPath.write_bytes(b"")
    if CaseName != "no-list":
        Environ["CODEQL_CHANGED_SCOPE"] = "1"
    Result = ProcessTools.run(
        [SysTools.executable, "-m", "tools.Security.Codeql.CheckFindings"],
        cwd=TmpPath,
        env=Environ,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert (Result.returncode == 0) is (CaseName == "out-of-scope"), (
        Result.stdout + Result.stderr
    )
    if CaseName in ("empty-list", "missing-list"):
        assert not (TmpPath / "CodeqlClassification.json").exists()
        return
    Records = JsonTools.loads((TmpPath / "CodeqlClassification.json").read_text())
    Expected = {
        "out-of-scope": ["out_of_scope", "out_of_scope"],
        "in-scope": ["out_of_scope", "blocking"],
        "no-list": ["blocking", "blocking"],
    }[CaseName]
    assert [Entry["classification"] for Entry in Records] == Expected
    assert [Entry["result"] for Entry in Records] == cast(
        list[dict[str, object]], Sarif["runs"]
    )[0]["results"]
    assert (
        JsonTools.loads((TmpPath / "CodeqlResults/Result.sarif").read_text()) == Sarif
    )


# fixture copies bind the enforcement subprocess to the exact committed bundle inputs
def PrepareRoot(TmpPath: Path) -> Path:
    RootPath = Path(__file__).resolve().parents[2]
    Manifest = JsonTools.loads(
        (RootPath / "Documentation/Planning/BundleManifest.json").read_text()
    )
    for FileName in ["Documentation/Planning/BundleManifest.json", *Manifest]:
        Target = TmpPath / str(FileName)
        Target.parent.mkdir(parents=True, exist_ok=True)
        _ = FileTools.copyfile(RootPath / FileName, Target)
    return RootPath
