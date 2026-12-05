# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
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
        super().__init__()
        self.RootPath = RootPath
        self.Outcomes = Outcomes
        self.Phases: list[str] = []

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
        Outcome = self.Outcomes[Index]
        Process = RunProcess(
            [
                PythonBinary,
                "-B",
                str(FilePath(__file__).with_name("CataloguePhasePeer.py")),
                Folder.name,
                PhaseName,
                Outcome,
            ],
            cwd=self.RootPath / Manifest.stem,
            capture_output=True,
            check=False,
            timeout=15,
        )
        Lifetime = {
            "phase": PhaseName,
            "exit_observed": Outcome != "unconfirmed",
            "exit_code": Process.returncode,
            "manifest_sha256": HashBytes(Manifest.read_bytes()).hexdigest(),
            "planned_retained_documents": CountValue,
            "unexpected_native_exit": Outcome not in {"registration", "validation"},
            "native_exit_code": (
                None
                if Outcome in {"registration", "validation"}
                else Process.returncode
            ),
            "worker_exit_code": Process.returncode,
            "timed_out": False,
        }
        _ = (Folder / "Lifetime.json").write_text(
            EncodeJson(Lifetime), encoding="utf-8"
        )
        if Process.returncode == 1:
            Classifier = ImportModule(
                "CaptureTools.Catalogue.SolidWorks.DesktopRetryKind"
            )
            RetryKind = Classifier.DesktopRetryKind(Lifetime, Process.stderr.decode())
            if RetryKind is None and Outcome != "unconfirmed":
                raise RuntimeError("nonretryable owned worker failure")
            if Outcome == "registration":
                assert RetryKind == "owned_registration_timeout"
            if RetryKind is not None:
                Lifetime["retry_kind"] = RetryKind
                _ = (Folder / "Lifetime.json").write_text(
                    EncodeJson(Lifetime), encoding="utf-8"
                )
            raise Recovery.DesktopPhaseFailure(Folder, Lifetime)
        Process.check_returncode()
        _ = (Folder / f"{PhaseName}-owner.json").write_text(
            EncodeJson(Lifetime), encoding="utf-8"
        )
        _ = (Folder / f"{PhaseName}-native.json").write_bytes(Process.stdout)
        return Folder
