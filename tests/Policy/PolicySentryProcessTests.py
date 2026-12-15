from __future__ import annotations

import json as JsonTools
import os as OsTools
import shutil as FileTools
import subprocess as Subprocess
import sys as System
import tempfile as Tempfile
from pathlib import Path as FilePath

from tests.Policy.RepoFixture import RepoFixture


# real git boundaries enforce vendor integrity and unrelated naming rules together
def CheckVendor() -> None:
    SourceRoot = FilePath(__file__).resolve().parents[2]
    VendorRoot = SourceRoot / "modules" / "PolicySentry"
    Manifest = JsonTools.loads(
        (VendorRoot / "Manifest.json").read_text(encoding="utf-8")
    )
    with Tempfile.TemporaryDirectory() as TmpPath:
        FixtureInfo = RepoFixture(FilePath(TmpPath))
        _ = FixtureInfo.RunGit("config", "core.autocrlf", "false")
        for NameText in [*Manifest["files"], "Manifest.json"]:
            Destination = FilePath(TmpPath) / "modules" / "PolicySentry" / NameText
            _ = Destination.parent.mkdir(parents=True, exist_ok=True)
            _ = FileTools.copyfile(VendorRoot / NameText, Destination)
        BaseRef = FixtureInfo.CommitAll("vendor")
        Command = [
            System.executable,
            "-m",
            "tools.Policy.CheckPaths",
            "--root",
            TmpPath,
        ]
        RunResult = Subprocess.run(
            Command, cwd=SourceRoot, capture_output=True, text=True, check=False
        )
        assert RunResult.returncode == 0, RunResult.stderr
        RunSteering(FixtureInfo, SourceRoot)
        RunMutations(FixtureInfo, Command, SourceRoot, BaseRef)


# separate boundary cases retain concrete failures for every changed inventory
def RunMutations(
    FixtureInfo: RepoFixture, Command: list[str], SourceRoot: FilePath, BaseRef: str
) -> None:
    FixtureInfo.WriteFile(
        "modules/PolicySentry/policy_sentry/bin/version.py", "changed\n"
    )
    HeadRef = FixtureInfo.CommitAll("tampered")
    for ArgItems in ([], ["--base", BaseRef, "--head", HeadRef]):
        RunResult = Subprocess.run(
            [*Command, *ArgItems],
            cwd=SourceRoot,
            capture_output=True,
            text=True,
            check=False,
        )
        assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
        assert "vendored source content mismatch" in RunResult.stderr
    RunExtraPaths(FixtureInfo, Command, SourceRoot, BaseRef)


# inventory additions and unrelated paths retain independent policy outcomes
def RunExtraPaths(
    FixtureInfo: RepoFixture, Command: list[str], SourceRoot: FilePath, BaseRef: str
) -> None:
    _ = FixtureInfo.RunGit("reset", "--hard", BaseRef)
    FixtureInfo.WriteFile("modules/PolicySentry/untracked_extra.py")
    _ = FixtureInfo.RunGit("add", "--all")
    RunResult = Subprocess.run(
        Command, cwd=SourceRoot, capture_output=True, text=True, check=False
    )
    assert RunResult.returncode == 2, RunResult.stderr
    assert "vendored source inventory mismatch" in RunResult.stderr
    _ = FixtureInfo.RunGit("reset", "--hard", BaseRef)
    FixtureInfo.WriteFile("modules/Other/bad_name.py")
    _ = FixtureInfo.RunGit("add", "--all")
    RunResult = Subprocess.run(
        Command, cwd=SourceRoot, capture_output=True, text=True, check=False
    )
    assert RunResult.returncode == 1, RunResult.stderr
    assert "PTH001" in RunResult.stdout


# real steering processes prove clean inventory and dirty changes have different outcomes
def RunSteering(FixtureInfo: RepoFixture, SourceRoot: FilePath) -> None:
    EnvValues = dict(OsTools.environ)
    EnvValues["PYTHONPATH"] = str(SourceRoot)
    TargetPath = "modules/PolicySentry/policy_sentry/bin/version.py"
    Command = [System.executable, "-m", "tools.Steering.SteeringCompliance", TargetPath]
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 0, RunResult.stdout + RunResult.stderr
    FixtureInfo.WriteFile(TargetPath, "tampered\n")
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
    _ = FixtureInfo.RunGit("restore", "--", TargetPath)
    BlobName = FixtureInfo.RunGit("rev-parse", "HEAD:" + TargetPath)
    _ = FixtureInfo.RunGit(
        "update-index", "--cacheinfo", "120000," + BlobName + "," + TargetPath
    )
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
    _ = FixtureInfo.RunGit("reset", "--hard", "HEAD")
    RunMoreStyles(FixtureInfo, Command, EnvValues)


# extra files and unrelated code remain subject to their own policy checks
def RunMoreStyles(
    FixtureInfo: RepoFixture, Command: list[str], EnvValues: dict[str, str]
) -> None:
    FixtureInfo.WriteFile("modules/PolicySentry/untracked_extra.py")
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
    (FixtureInfo.RootPath / "modules/PolicySentry/untracked_extra.py").unlink()
    RunMissing(FixtureInfo, Command, EnvValues)
    FixtureInfo.WriteFile("modules/Other/Good.py", "bad_name = 1\n")
    RunResult = Subprocess.run(
        [*Command, "modules/Other/Good.py"],
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 1, RunResult.stdout + RunResult.stderr
    assert "NAM001" in RunResult.stdout


# missing source or manifest bytes must never authorize the external source exception
def RunMissing(
    FixtureInfo: RepoFixture, Command: list[str], EnvValues: dict[str, str]
) -> None:
    ManifestPath = "modules/PolicySentry/Manifest.json"
    FixtureInfo.WriteFile(ManifestPath, "{}\n")
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
    _ = FixtureInfo.RunGit("restore", "--", ManifestPath)
    SourcePath = "modules/PolicySentry/policy_sentry/bin/cli.py"
    (FixtureInfo.RootPath / SourcePath).unlink()
    RunResult = Subprocess.run(
        Command,
        cwd=FixtureInfo.RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 2, RunResult.stdout + RunResult.stderr
    _ = FixtureInfo.RunGit("restore", "--", SourcePath)
