import json as JsonTools
import os as OsTools
from pathlib import Path
import subprocess as ProcessTools
import sys as SysTools

import pytest as Pytest

from convert import __file__ as SourceFile
from tests.Convert.Integration.Fusion.Offset.OffsetArchiveTests import KOffsetSource
from tests.Convert.Integration.Fusion.Offset.OffsetCloneArchive import MakeOffsetClone
from tests.Convert.Integration.Fusion.Offset.OffsetCloneFault import AlterClone


# executable publication must enforce complete duplicate proof before creating any decoded working file
@Pytest.mark.parametrize(
    "Fault", ("none", "geometry", "attribute", "current", "edited")
)
def CheckCloneCli(TmpPath: Path, Fault: str) -> None:
    assert SourceFile is not None
    RootPath = Path(SourceFile).resolve().parents[2]
    Environment = {
        **OsTools.environ,
        "PYTHONPATH": OsTools.pathsep.join(
            (str(RootPath / "src"), str(RootPath / "Cli"))
        ),
    }
    Payload = (
        KOffsetSource.with_name("OffsetFaceEditDistanceMm.f3d").read_bytes()
        if Fault == "edited"
        else MakeOffsetClone(KOffsetSource.read_bytes())
    )
    if Fault not in ("none", "edited"):
        Payload = AlterClone(Payload, Fault)
    Source = TmpPath / "RetainedOffset.f3d"
    _ = Source.write_bytes(Payload)
    Target = TmpPath / "Decoded.json"
    Result = ProcessTools.run(
        [
            SysTools.executable,
            "-m",
            "KitCli",
            "decode",
            str(Source),
            "--output",
            str(Target),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if Fault != "none":
        assert Result.returncode != 0 and not Target.exists()
        if Fault == "edited":
            assert "unqualified bulk stream slack" in Result.stdout + Result.stderr
        return
    assert Result.returncode == 0, Result.stdout + Result.stderr
    Published = JsonTools.loads(Target.read_bytes())
    assert Published["kind"] == "kit.decode" and Published["partial"] is False
    assert len(Published["document"]["bodies"]["$tuple"]) == 1
    assert len(Published["document"]["feature_timeline"]["$tuple"]) == 3
