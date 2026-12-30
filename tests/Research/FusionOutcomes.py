import json as JsonCodec
import subprocess as Subprocess
import sys as System
from pathlib import Path as FilePath

from tests.Research.Census.CheckMutations import CheckMutations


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
    assert len(Transitions) == 51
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
    CheckMutations(
        CensusPath,
        TempPath,
        CheckArgs,
        (
            Transitions[0]["path"],
            *MovePaths,
            "re/Fusion/Study/faceedits-3f120cbee8d9/offset_positive.f3d",
            "re/Fusion/Study/holes-926347c1eaa8/simple.f3d",
            "re/Fusion/Study/holeplacements-04adf73afe93/sketch_point.f3d",
            "re/Fusion/Study/bodymodes-405fbd002680/mirror_yz.f3d",
            "re/Fusion/Study/mirrorfeatures-1ffa1b15c612/feature_identical.f3d",
        ),
    )
