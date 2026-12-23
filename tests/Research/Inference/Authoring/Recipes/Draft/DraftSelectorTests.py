# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.Research.Inference.Authoring.Recipes.RunProbe import RunProbe
from tests.Research.Inference.Authoring.SolidWorks.CompilerEnv import CompilerEnv
from tests.Research.Inference.Authoring.SolidWorks.NativeInterop import LoadInterop
from tests.Research.Inference.Authoring.SolidWorks.SystemShell import SystemShell
from tests.Research.SupervisorClient import KRepoRoot


# a native compiler process proves six original face ownership and ambiguous refusal before any application can start
def CheckDraftFaces(TmpPath: FilePath) -> None:
    Compiled = RunProbe(TmpPath, "compile", {"recipe": "draft-neutral"})
    assert Compiled.returncode == 0, Compiled.stderr
    CasePath = TmpPath / "Case.json"
    _ = CasePath.write_text(Compiled.stdout, encoding="utf-8")
    ExePath, Interop = LoadInterop()
    ShellPath = SystemShell()
    NativeRoot = KRepoRoot / "re/automation/CaptureTools/Catalogue/SolidWorks"
    OutputPath = TmpPath / "NeverCreated"
    Environment = CompilerEnv(
        NativeRoot / "RunSolidWorks.ps1",
        CasePath,
        OutputPath,
        ExePath,
        Interop,
        ShellPath,
    )
    Environment["KIT_DRAFT_SELECTOR_PROBE"] = str(NativeRoot / "DraftSelectorProbe.ps1")
    Process = RunProcess(
        [
            str(ShellPath),
            "-NoProfile",
            "-NonInteractive",
            "-STA",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            "$ErrorActionPreference='Stop'; & $env:KIT_COMPILE_SCRIPT -CasePath $env:KIT_COMPILE_CASE "
            + "-OutputDirectory $env:KIT_COMPILE_OUTPUT -ExecutablePath $env:KIT_COMPILE_EXECUTABLE "
            + "-InteropAssembly $env:KIT_COMPILE_INTEROP -Phase first -CompileOnly; & $env:KIT_DRAFT_SELECTOR_PROBE",
        ],
        cwd=KRepoRoot,
        env=Environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert "without starting an application" in Process.stdout
    assert (
        "missing-refusal,duplicate-refusal,shifted-refusal,nonfinite-refusal"
        in Process.stdout
    )
    assert "native-entrypoint-refusals:12" in Process.stdout
    assert not OutputPath.exists()
