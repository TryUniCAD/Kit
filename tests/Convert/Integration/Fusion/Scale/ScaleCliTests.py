from hashlib import sha256 as ShaDigest
import json as JsonLib
import os as OsLayer
from pathlib import Path as FilePath
import subprocess as ProcessLayer
import sys as System

import pytest as Pytest

from tests.Convert.Api.ScaleNativeTests import KNativeCases, KNativeRoot
from tests.Convert.Integration.Fusion.Scale.AlterScaleField import AlterScaleField


# the executable must publish strict baseline semantics and preserve the specific edited act refusal without marking a partial result complete
@Pytest.mark.parametrize("CaseIndex", (0, 1))
def CheckScaleCli(TmpPath: FilePath, CaseIndex: int) -> None:
    RootPath = FilePath(__file__).resolve().parents[5]
    Source = KNativeRoot / KNativeCases[CaseIndex][0]
    assert ShaDigest(Source.read_bytes()).hexdigest() == KNativeCases[CaseIndex][1]
    Environment = dict(OsLayer.environ)
    Environment["PYTHONPATH"] = OsLayer.pathsep.join(
        (str(RootPath / "src"), str(RootPath / "Cli"))
    )
    Output = TmpPath / "Document.json"
    Result = ProcessLayer.run(
        [
            System.executable,
            "-m",
            "KitCli",
            "decode",
            str(Source),
            "--output",
            str(Output),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if CaseIndex:
        assert Result.returncode != 0
        assert "unqualified bulk stream slack" in Result.stdout + Result.stderr
        assert not Output.exists()
        return
    assert Result.returncode == 0, Result.stdout + Result.stderr
    Record = JsonLib.loads(Output.read_text())
    assert Record["partial"] is False and Record["layer"] == "neutral"
    Document = Record["document"]
    assert len(Document["feature_timeline"]["$tuple"]) == 3
    Feature = Document["feature_timeline"]["$tuple"][-1]
    assert Feature["definition"]["$type"].endswith("BoundScale")
    assert Document["metadata"]["fusion.read_only"] is True
    assert not Document["diagnostics"]["$tuple"] and Document["brep"] is not None
    Topology = Document["bodies"]["$tuple"][0]["topology"]
    assert (Topology["volume"], Topology["surface_area"]) == (64000, 11200)
    assert (
        Topology["face_count"],
        Topology["edge_count"],
        Topology["vertex_count"],
    ) == (6, 12, 8)


# a native saved binding contradiction must fail at the actual cli boundary before writing an apparently qualified document
def CheckScaleBad(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[5]
    Environment = dict(OsLayer.environ)
    Environment["PYTHONPATH"] = OsLayer.pathsep.join(
        (str(RootPath / "src"), str(RootPath / "Cli"))
    )
    Source = TmpPath / "WrongFactor.f3d"
    _ = Source.write_bytes(
        AlterScaleField(KNativeRoot / KNativeCases[0][0], 306, "value", 3.0).getvalue()
    )
    Output = TmpPath / "Refused.json"
    Result = ProcessLayer.run(
        [
            System.executable,
            "-m",
            "KitCli",
            "decode",
            str(Source),
            "--output",
            str(Output),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode != 0
    assert "binding and driving parameter differ" in Result.stdout + Result.stderr
    assert not Output.exists()
