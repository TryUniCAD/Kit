import json as JsonLib
import os as OsLayer
from pathlib import Path as FilePath
import subprocess as ProcessLayer
import sys as System

import pytest as Pytest

from convert import __file__ as SourceFile
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorArchive import (
    KMirrorCases,
    KMirrorRoot,
)


# executable strict decoding must publish the checked solid while edited tail refusals leave no misleading output
@Pytest.mark.parametrize("CaseIndex", (0, 1))
def CheckMirrorCli(TmpPath: FilePath, CaseIndex: int) -> None:
    assert SourceFile is not None
    ReaderRoot = FilePath(SourceFile).resolve().parents[2]
    Environment = dict(OsLayer.environ)
    Environment["PYTHONPATH"] = OsLayer.pathsep.join(
        (str(ReaderRoot / "src"), str(ReaderRoot / "Cli"))
    )
    Target = TmpPath / "Decoded.json"
    Result = ProcessLayer.run(
        [
            System.executable,
            "-m",
            "KitCli",
            "decode",
            str(KMirrorRoot / KMirrorCases[CaseIndex][0]),
            "--output",
            str(Target),
        ],
        cwd=ReaderRoot,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if CaseIndex:
        assert Result.returncode != 0 and not Target.exists()
        assert "unqualified bulk stream slack" in Result.stdout + Result.stderr
        return
    assert Result.returncode == 0, Result.stdout + Result.stderr
    Published = JsonLib.loads(Target.read_bytes())
    assert Published["kind"] == "kit.decode" and Published["partial"] is False
    Document = Published["document"]
    assert len(Document["bodies"]["$tuple"]) == 2
    assert len(Document["feature_timeline"]["$tuple"]) == 3
    assert Document["metadata"]["fusion.read_only"] is True
