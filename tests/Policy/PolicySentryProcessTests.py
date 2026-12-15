from __future__ import annotations

import json as JsonTools
import shutil as FileTools
import subprocess as Subprocess
import sys as System
import tempfile as Tempfile
from pathlib import Path as FilePath

from tests.Policy.RepoFixture import RepoFixture


# real git boundaries enforce vendor integrity and unrelated naming rules together
def CheckVendorIntegrity() -> None:
    SourceRoot = FilePath(__file__).resolve().parents[2]
    VendorRoot = SourceRoot / "modules" / "PolicySentry"
    Manifest = JsonTools.loads(
        (VendorRoot / "Manifest.json").read_text(encoding="utf-8")
    )
    with Tempfile.TemporaryDirectory() as TmpPath:
        FixtureInfo = RepoFixture(FilePath(TmpPath))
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
