import json as JsonCodec
import subprocess as Subprocess
import sys as System
from pathlib import Path as FilePath

from tests.Research.Census.AlterOutcome import AlterOutcomeMut


# inventory coverage needs explicit outcome verification so partial discovery cannot appear complete
def CheckOutcomes(CensusPath: FilePath, TempPath: FilePath) -> None:
    Report = JsonCodec.loads(CensusPath.read_text())
    assert len(Report["assets"]) == 714
    CheckArgs = [
        System.executable,
        str(FilePath(__file__).resolve().parents[2] / "re/automation/FusionCensus.py"),
        "check",
        "--expected",
        str(
            FilePath(__file__).resolve().parents[2]
            / "re/automation/FusionOutcomes.json"
        ),
        "--actual",
    ]
    SameRun = Subprocess.run(
        [*CheckArgs, str(CensusPath)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert SameRun.returncode == 0, (SameRun.stdout, SameRun.stderr)
    Comparison = JsonCodec.loads(SameRun.stdout)
    Transitions = Comparison["diagnostic_transitions"]
    assert len(Transitions) == 20
    ByPath = {Entry["path"]: Entry for Entry in Transitions}
    assert len(ByPath) == len(Transitions)
    for Entry in Transitions:
        Before = Entry["expected"]
        After = Entry["actual"]
        assert Before["outcome"] == "decoded" and Before["reader_mode"] == "partial"
        assert Before["strict_rejection"] != After["strict_rejection"]
        assert After == {**Before, "strict_rejection": After["strict_rejection"]}
    MovePaths = (
        "re/Fusion/Study/movemodes-34cba3ced135/point_to_point.f3d",
        "re/Fusion/Study/movemodes-34cba3ced135/point_to_position.f3d",
    )
    for AssetPath in MovePaths:
        assert ByPath[AssetPath]["actual"]["strict_rejection"] == (
            "Native Move requires exactly sketch extrusion move history"
        )
    assert Comparison["changes"] == []
    assert Comparison["manifest_binding"] == "pinned_attribution_metadata_migration"
    assert (
        Comparison["baseline_manifest_sha256"]
        == "4cc8fb707641ecde29a04b5dafa1ecbf7e706a839550a4af3b8807d19b64d4e2"
    )
    assert (
        Comparison["observed_manifest_sha256"]
        == Report["observation"]["manifest_sha256"]
    )
    assert (
        Comparison["observed_manifest_sha256"]
        == "905b547f47e6b649b190bee11964067ce8dfa81ec8d43fd15e1c37f8d6eda05c"
    )
    FirstPath = Transitions[0]["path"]
    Cases = [
        (CaseName, FirstPath)
        for CaseName in ("missing", "improved", "duplicate", "source", "corpus")
    ]
    Cases.extend(
        (CaseName, AssetPath)
        for AssetPath in (FirstPath, *MovePaths)
        for CaseName in ("diagnostic", "bytes", "mode")
    )
    for CaseName, AssetPath in Cases:
        Changed = JsonCodec.loads(CensusPath.read_text())
        AlterOutcomeMut(Changed, CaseName, AssetPath)
        ChangedPath = TempPath / f"{CaseName}.json"
        _ = ChangedPath.write_text(JsonCodec.dumps(Changed))
        ChangedRun = Subprocess.run(
            [*CheckArgs, str(ChangedPath)],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert ChangedRun.returncode == (
            3
            if CaseName in ("missing", "improved", "diagnostic", "bytes", "mode")
            else 1
        ), ChangedRun.stderr
