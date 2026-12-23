# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from json import dumps
from pathlib import Path
from subprocess import run

from tests.Research.Inference.Authoring.SolidWorks.CompilerEnv import CompilerEnv
from tests.Research.Inference.Authoring.SolidWorks.NativeInterop import LoadInterop
from tests.Research.Inference.Authoring.SolidWorks.SystemShell import SystemShell
from tests.Research.SupervisorClient import KRepoRoot


# actual compiled capture receipts must survive unavailable native interfaces and secondary cleanup failures
def CheckFailureLog(TmpPath: Path) -> None:
    ExePath, Interop = LoadInterop()
    ShellPath = SystemShell()
    CasePath = TmpPath / "ConfiguredCase.json"
    OutputPath = TmpPath / "Capture"
    _ = CasePath.write_text(
        dumps(
            {
                "recipe": "P03",
                "parameters": {"width_mm": 40, "height_mm": 14, "depth_mm": 10},
                "options": {"basis": "XY", "direction": 1, "termination": "blind"},
            }
        ),
        encoding="utf-8",
    )
    ScriptPath = (
        KRepoRoot / "re/automation/CaptureTools/Catalogue/SolidWorks/RunSolidWorks.ps1"
    )
    Process = run(
        [
            str(ShellPath),
            "-NoProfile",
            "-NonInteractive",
            "-STA",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(Path(__file__).with_name("FailureDiagnostics.ps1")),
        ],
        cwd=KRepoRoot,
        env=CompilerEnv(ScriptPath, CasePath, OutputPath, ExePath, Interop, ShellPath),
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert "retained the primary failure without a native application" in Process.stdout
    assert (OutputPath / "first-timings.json").is_file()
