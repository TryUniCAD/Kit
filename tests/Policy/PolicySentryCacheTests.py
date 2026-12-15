from __future__ import annotations

import os as OsTools
import shutil as FileTools
import subprocess as Subprocess
import sys as System
from pathlib import Path as FilePath


# real sync processes reveal stale wheel reuse when reviewed source changes
def CheckUvCache(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[2]
    VendorRoot = TmpPath / "Vendor"
    PackageDir = VendorRoot / "cacheprobe"
    PackageDir.mkdir(parents=True)
    CacheText = (
        (RootPath / "modules/PolicySentry/pyproject.toml")
        .read_text(encoding="utf-8")
        .split("[tool.uv]", 1)[1]
    )
    VendorText = (
        '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n[project]\nname = "cache-probe"\nversion = "1.0.0"\n[tool.uv]\n'
        + CacheText
    )
    _ = (VendorRoot / "pyproject.toml").write_text(VendorText, encoding="utf-8")
    _ = (TmpPath / "pyproject.toml").write_text(
        '[project]\nname = "cache-fixture"\nversion = "1.0.0"\ndependencies = ["cache-probe==1.0.0"]\n[tool.uv]\npackage = false\n[tool.uv.sources]\ncache-probe = { path = "Vendor" }\n',
        encoding="utf-8",
    )
    SourcePath = PackageDir / "__init__.py"
    ManifestPath = VendorRoot / "Manifest.json"
    _ = SourcePath.write_text('VALUE = "first"\n', encoding="utf-8")
    _ = ManifestPath.write_text("first\n", encoding="utf-8")
    RunSync(TmpPath, SourcePath, ManifestPath)


# the same cache and environment must install new bytes after the manifest changes
def RunSync(TmpPath: FilePath, SourcePath: FilePath, ManifestPath: FilePath) -> None:
    Executable = FileTools.which("uv")
    assert Executable is not None
    EnvValues = dict(OsTools.environ)
    EnvValues["UV_CACHE_DIR"] = str(TmpPath / "Cache")
    EnvValues["UV_PROJECT_ENVIRONMENT"] = str(TmpPath / ".venv")
    _ = EnvValues.pop("VIRTUAL_ENV", None)
    EnvValues["UV_PYTHON_DOWNLOADS"] = "never"
    Command = [Executable, "sync", "--python", System.executable]
    RunResult = Subprocess.run(
        Command, cwd=TmpPath, env=EnvValues, capture_output=True, text=True, check=False
    )
    assert RunResult.returncode == 0, RunResult.stdout + RunResult.stderr
    AssertValue(TmpPath, "first")
    Metadata = (SourcePath.parents[1] / "pyproject.toml").read_bytes()
    _ = SourcePath.write_text('VALUE = "second"\n', encoding="utf-8")
    _ = ManifestPath.write_text("second\n", encoding="utf-8")
    StatInfo = ManifestPath.stat()
    OsTools.utime(
        ManifestPath, ns=(StatInfo.st_atime_ns, StatInfo.st_mtime_ns + 2_000_000_000)
    )
    RunResult = Subprocess.run(
        Command, cwd=TmpPath, env=EnvValues, capture_output=True, text=True, check=False
    )
    assert RunResult.returncode == 0, RunResult.stdout + RunResult.stderr
    AssertValue(TmpPath, "second")
    assert (SourcePath.parents[1] / "pyproject.toml").read_bytes() == Metadata


# importing from the isolated environment verifies installed bytes rather than build logs
def AssertValue(TmpPath: FilePath, Expected: str) -> None:
    PythonPath = (
        TmpPath
        / ".venv"
        / ("Scripts/python.exe" if OsTools.name == "nt" else "bin/python")
    )
    RunResult = Subprocess.run(
        [
            str(PythonPath),
            "-c",
            "import cacheprobe; print(cacheprobe.__file__); print(cacheprobe.VALUE)",
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode == 0, RunResult.stderr
    OutputLines = RunResult.stdout.splitlines()
    assert (
        FilePath(OutputLines[0]).resolve().is_relative_to((TmpPath / ".venv").resolve())
    )
    assert OutputLines[1] == Expected
