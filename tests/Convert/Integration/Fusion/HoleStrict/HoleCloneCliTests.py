import json as JsonLib
import os as OsLayer
from pathlib import Path as FilePath
import subprocess as ProcessLayer
import sys as System

import pytest as Pytest

from convert import __file__ as SourceFile
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import KHoleCases, KHoleRoot
from tests.Convert.Integration.Fusion.HoleStrict.HoleCloneArchive import MakeHoleClone
from tests.Convert.Integration.Fusion.HoleStrict.HoleCloneFault import HoleCloneFault
from tests.Convert.Integration.Fusion.HoleStrict.SnapshotFault import SnapshotFault


# executable publication must enforce complete duplicate proof before creating any decoded output from a saved archive
@Pytest.mark.parametrize("Fault", ("none", "geometry", "attribute"))
def CheckCloneCli(TmpPath: FilePath, Fault: str) -> None:
    assert SourceFile is not None
    ReaderRoot = FilePath(SourceFile).resolve().parents[2]
    Environment = dict(OsLayer.environ)
    Environment["PYTHONPATH"] = OsLayer.pathsep.join(
        (str(ReaderRoot / "src"), str(ReaderRoot / "Cli"))
    )
    Payload = MakeHoleClone((KHoleRoot / KHoleCases[0][0]).read_bytes())
    if Fault == "geometry":
        Payload = SnapshotFault(Payload, 7)
    elif Fault == "attribute":
        Payload = HoleCloneFault(Payload, Fault)
    Source = TmpPath / "Retained.f3d"
    _ = Source.write_bytes(Payload)
    Target = TmpPath / "Decoded.json"
    Result = ProcessLayer.run(
        [
            System.executable,
            "-m",
            "KitCli",
            "decode",
            str(Source),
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
    if Fault != "none":
        assert Result.returncode != 0 and not Target.exists()
        assert "complete selected sketch duplicate" in Result.stdout + Result.stderr
        return
    assert Result.returncode == 0, Result.stdout + Result.stderr
    Published = JsonLib.loads(Target.read_bytes())
    assert Published["kind"] == "kit.decode" and Published["partial"] is False
    Document = Published["document"]
    assert len(Document["bodies"]["$tuple"]) == 1
    assert len(Document["feature_timeline"]["$tuple"]) == 3
    assert Document["metadata"]["fusion.read_only"] is True
