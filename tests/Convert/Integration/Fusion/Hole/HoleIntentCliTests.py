import json as JsonLib
import os as OsLayer
from pathlib import Path as FilePath
import subprocess as ProcessLayer
import sys as System

import pytest as Pytest

from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import KHoleCases, KHoleRoot


# executable strict baseline and edited partial publication must remain distinct while preserving actual hole pose support and live controls
@Pytest.mark.parametrize("Sample,Checksum,Diameter,Depth", KHoleCases)
def CheckHoleCli(
    TmpPath: FilePath, Sample: str, Checksum: str, Diameter: float, Depth: float
) -> None:
    _ = Checksum, Diameter, Depth
    RootPath = FilePath(__file__).resolve().parents[5]
    Environment = dict(OsLayer.environ)
    Environment["PYTHONPATH"] = OsLayer.pathsep.join(
        (str(RootPath / "src"), str(RootPath / "Cli"))
    )
    Source = KHoleRoot / Sample
    Target = TmpPath / "Strict.json"
    Strict = ProcessLayer.run(
        [
            System.executable,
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
    assert Strict.returncode == (0 if Sample == "HoleBaseline.f3d" else 1)
    assert Target.exists() == (Sample == "HoleBaseline.f3d")
    Corpus = TmpPath / "CurrentCorpus.json"
    Binding = ProcessLayer.run(
        [
            System.executable,
            str(
                RootPath / "re/CadCampaign20261204/SemanticDelivery/CandidateCorpus.py"
            ),
            "--root",
            str(RootPath),
            "--output",
            str(Corpus),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Binding.returncode == 0, Binding.stdout + Binding.stderr
    Current = Corpus.read_bytes()
    Repeated = ProcessLayer.run(
        Binding.args,
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Repeated.returncode != 0 and Corpus.read_bytes() == Current
    Partial = ProcessLayer.run(
        [
            System.executable,
            "-m",
            "KitCli",
            "research",
            "--root",
            str(RootPath),
            "--offline",
            "fusion",
            "--manifest",
            str(Corpus),
            "--asset",
            Source.relative_to(RootPath).as_posix(),
            "--allow-partial",
            "--output",
            str(TmpPath / "Partial"),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Partial.returncode == 0, Partial.stdout + Partial.stderr
    Record = JsonLib.loads((TmpPath / "Partial/summary.json").read_text())
    assert JsonLib.loads(Current)["source_revision"] == Record["sdk_revision"]
    assert Record["counts"] == {
        "assets": 1,
        "decoded": 1,
        "partial": 0 if Sample == "HoleBaseline.f3d" else 1,
        "strict": 1 if Sample == "HoleBaseline.f3d" else 0,
        "reader_error": 0,
        "rejected": 0,
    }
    assert (
        Record["portable_complete"] is False
        and Record["native_acceptance"] == "not_established"
    )
    Document = JsonLib.loads(
        (
            TmpPath / "Partial" / Record["assets"][0]["directory"] / "document.json"
        ).read_bytes()
    )
    assert Document["feature_timeline"]["$tuple"][-1]["definition"]["$type"].endswith(
        "BoundHole"
    )
    assert len(Document["bodies"]["$tuple"]) == (
        1 if Sample == "HoleBaseline.f3d" else 0
    )
    assert (Document["brep"] is not None) == (Sample == "HoleBaseline.f3d")
    assert Document["metadata"]["fusion.read_only"] is True
    assert Document["metadata"]["kit.research_read_status"] == "unqualified"
