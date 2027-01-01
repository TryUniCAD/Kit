import os as OsTools
import subprocess as ProcessTools
from pathlib import Path
from tests.Policy.GeneratedCoverage.CopyPlan import CopyPlan
from tests.Policy.GeneratedCoverage.CommitPlanTree import CommitPlanTree


# real project inputs and isolated git objects exercise reconstruction without changing checkout state or publishing refs
def CreatePlan(TempPath: Path, CaseName: str) -> tuple[str, str, dict[str, str]]:
    RootPath = Path(__file__).resolve().parents[3]
    Revision = ProcessTools.run(
        ["git", "rev-parse", "HEAD"],
        cwd=RootPath,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    GitDir = ProcessTools.run(
        ["git", "rev-parse", "--absolute-git-dir"],
        cwd=RootPath,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    EnvState = {
        "PATH": OsTools.environ.get("PATH", OsTools.defpath),
        "SYSTEMROOT": OsTools.environ.get("SYSTEMROOT", ""),
        "TEMP": str(TempPath),
        "TMP": str(TempPath),
        "PYTHONUTF8": "1",
        "GIT_DIR": GitDir,
        "GIT_WORK_TREE": str(TempPath),
        "GIT_INDEX_FILE": str(TempPath / "Index"),
        "GIT_AUTHOR_NAME": "Coverage process",
        "GIT_AUTHOR_EMAIL": "coverage@example.invalid",
        "GIT_COMMITTER_NAME": "Coverage process",
        "GIT_COMMITTER_EMAIL": "coverage@example.invalid",
    }
    ProcessInfo = ProcessTools.run(
        ["git", "read-tree", Revision], cwd=TempPath, env=EnvState, check=False
    )
    assert ProcessInfo.returncode == 0, ProcessInfo.stderr
    if CaseName == "budget":
        BaseNames = CopyPlan(RootPath, TempPath, "base", EnvState)
        ProcessInfo = ProcessTools.run(
            ["git", "add", "--", *BaseNames], cwd=TempPath, env=EnvState, check=True
        )
        assert ProcessInfo.returncode == 0
        Revision = CommitPlanTree(TempPath, EnvState, Revision)
    FileNames = CopyPlan(RootPath, TempPath, CaseName, EnvState)
    ProcessInfo = ProcessTools.run(
        ["git", "add", "--", *FileNames], cwd=TempPath, env=EnvState, check=False
    )
    assert ProcessInfo.returncode == 0, ProcessInfo.stderr
    if CaseName in ("symlink", "viewsymlink"):
        FileName = "Documentation/Planning/Generated/" + (
            "BoardData.js" if CaseName == "symlink" else "Gantt.svg"
        )
        SourceBlob = ProcessTools.run(
            ["git", "rev-parse", f":{FileName}"],
            cwd=TempPath,
            env=EnvState,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        ProcessInfo = ProcessTools.run(
            ["git", "update-index", "--cacheinfo", "120000", SourceBlob, FileName],
            cwd=TempPath,
            env=EnvState,
            capture_output=True,
            check=False,
        )
        assert ProcessInfo.returncode == 0, ProcessInfo.stderr
    HeadSha = CommitPlanTree(TempPath, EnvState, Revision)
    return Revision, HeadSha, EnvState
