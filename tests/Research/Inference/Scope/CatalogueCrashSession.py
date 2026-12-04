# SPDX-License-Identifier: MIT
from hashlib import sha256 as HashBytes
from importlib import import_module as ImportModule
from json import dumps as EncodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonBinary
from types import SimpleNamespace


# the phase peer provides real output and exit boundaries without a licensed process
class CrashSession:

    # each group gets its own attempt sequence so accidental replay remains observable
    def __init__(self, RootPath: FilePath, Outcomes: tuple[str, ...]) -> None:
        self.RootPath = RootPath
        self.Outcomes = Outcomes
        self.Phases: list[str] = []
        self.Attempts: list[FilePath] = []

    # the runtime expects the capture root on the same interface as a desktop session
    def AsSession(self) -> SimpleNamespace:
        return SimpleNamespace(root=self.RootPath, phase=self.RunPhase)

    # process exit status drives recovery while exclusive writes reveal stale output
    def RunPhase(self, Manifest: FilePath, PhaseName: str, CountValue: int) -> FilePath:
        Recovery = ImportModule("CaptureTools.Catalogue.SolidWorks.DesktopRecovery")
        Index = len(self.Phases)
        Folder = self.RootPath / f"{Manifest.stem}-{Index}"
        Folder.mkdir()
        self.Phases.append(PhaseName)
        self.Attempts.append(Folder)
        Outcome = self.Outcomes[Index]
        Inputs = (self.RootPath / Manifest.stem, Manifest.stem)
        Process = RunProcess(
            [
                PythonBinary,
                "-B",
                str(FilePath(__file__).with_name("CataloguePhasePeer.py")),
                str(Folder),
                PhaseName,
                Outcome,
                *map(str, Inputs),
            ],
            capture_output=True,
            check=False,
            timeout=15,
        )
        Life = {
            "phase": PhaseName,
            "exit_observed": Outcome != "unconfirmed",
            "exit_code": Process.returncode,
            "manifest_sha256": HashBytes(Manifest.read_bytes()).hexdigest(),
            "planned_retained_documents": CountValue,
        }
        _ = (Folder / "Lifetime.json").write_text(EncodeJson(Life), encoding="utf-8")
        if Process.returncode == 1:
            raise Recovery.DesktopPhaseFailure(Folder, Life)
        Process.check_returncode()
        _ = (Folder / f"{PhaseName}-owner.json").write_text(
            EncodeJson(Life), encoding="utf-8"
        )
        _ = (Folder / f"{PhaseName}-native.json").write_bytes(Process.stdout)
        return Folder
