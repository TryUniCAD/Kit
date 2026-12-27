from pathlib import Path as FilePath
from subprocess import run as RunProcess
import sys as SystemArgs

from pytest import mark as TestMark

from tests.Policy.ResearchCi.SeedResearch import SeedResearch


# committed candidate processes must reject invalid research while syntax inspection never executes changed programs
@TestMark.parametrize(
    "CaseMode,FileName,Payload,IsPassing",
    (
        ("python", "Example.py", "raise RuntimeError('must not execute')", True),
        ("bad-python", "Example.py", "def broken(", False),
        ("json", "Receipt.json", "{}", True),
        ("bad-json", "Receipt.json", "{", False),
        ("jsonl", "Receipt.jsonl", '{}\n{"ok":true}\n', True),
        ("bad-jsonl", "Receipt.jsonl", "{}\n{", False),
        ("executable", "Payload.bin", "MZbad", False),
        ("bad-uppercase", "Receipt.JSON", "{", False),
        ("disguised", "Sample.f3d", "#!/bin/sh", False),
        ("library", "Library.dll", "not licensed software", False),
    ),
)
def CheckArtifacts(
    CaseMode: str, FileName: str, Payload: str, IsPassing: bool, TmpPath: FilePath
) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    GitArgs, BaseSha = SeedResearch(TmpPath)
    SourcePath = TmpPath / FileName
    _ = SourcePath.write_text(Payload, encoding="utf-8")
    _ = RunProcess([*GitArgs, "add", "--", FileName], check=True, capture_output=True)
    TreeSha = RunProcess(
        [*GitArgs, "write-tree"], check=True, capture_output=True, text=True
    ).stdout.strip()
    HeadSha = RunProcess(
        [*GitArgs, "commit-tree", TreeSha, "-p", BaseSha, "-m", CaseMode],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    _ = RunProcess(
        [*GitArgs, "checkout", "--detach", HeadSha], check=True, capture_output=True
    )
    Result = RunProcess(
        [
            SystemArgs.executable,
            str(RootPath / ".github/scripts/Research/CheckResearch.py"),
            BaseSha,
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert (Result.returncode == 0) == IsPassing, Result.stdout + Result.stderr
