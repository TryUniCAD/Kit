# SPDX-License-Identifier: MIT
from importlib import import_module as ImportModule
from json import dumps as EncodeJson
from os import environ as ProcessEnvironment
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import argv as Arguments, executable as PythonExecutable
from types import SimpleNamespace as Record

from pytest import raises as ExpectError

# the operated fixture resolves the actual research modules in the candidate checkout
KRoot = FilePath(__file__).resolve().parents[3]


# a real child publishes the phase receipt before a replacement process examines the circuit
def RunPeer(Action: str, RunRoot: FilePath) -> None:
    Module = ImportModule("CaptureTools.Catalogue.SolidWorks.CatalogueReliability")
    Records = ImportModule("Records")
    Attempt = RunRoot / "NativeAttempts" / "Attempt" / "Capture"
    Checkpoints = Record(run=RunRoot, directory=RunRoot / "NativeCheckpoints" / "Bound")
    Rows = [
        {"configuration": str(Attempt / Name / "ConfiguredCase.json"), "output": str(Attempt / Name)}
        for Name in ("Canary", "Sibling", "Independent")
    ]
    LifeFolder = Attempt / "first-phase"

    if Action == "write":
        for Index, Row in enumerate(Rows):
            Configuration = FilePath(Row["configuration"])
            Configuration.parent.mkdir(parents=True)
            _ = Configuration.write_text(EncodeJson({
                "recipe": "Shared" if Index < 2 else "Independent", "index": Index
            }), encoding="utf-8")
        Checkpoints.directory.mkdir(parents=True)
        LifeFolder.mkdir()
        (Canary,) = Module.split_canaries(Rows, set())[0]
        assert Canary == Rows[0]
        Group = Attempt / "Group.json"
        _ = Group.write_text(EncodeJson({"cases": [Canary]}), encoding="utf-8")
        Timing = FilePath(Canary["output"]) / "first-timings.json"
        _ = Timing.write_text(EncodeJson({
            "phase": "first", "pid": 42, "completed": False, "failed_stage": "author",
            "failure": "primary semantic failure", "document_cleanup_failures": ["secondary cleanup failure"]
        }), encoding="utf-8")
        Primary = Module.phase_failure(Group, "first", 42)
        assert Primary["case_pin"] == Records.digest(Records.read_record(Canary["configuration"]))
        assert Primary["document_cleanup_failures"] == ["secondary cleanup failure"]
        _ = (LifeFolder / "Lifetime.json").write_text(EncodeJson({
            "exit_observed": True, "primary_case_failure": Primary
        }), encoding="utf-8")
        Module.retain_canary(Checkpoints, Module.DesktopCaseFailure(LifeFolder, Primary))
        return

    Rejected: dict[str, str] = {}
    if Action == "tamper":
        Lifetime = LifeFolder / "Lifetime.json"
        _ = Lifetime.write_bytes(Lifetime.read_bytes() + b"\n")
        with ExpectError(ValueError, match="owned failure evidence changed"):
            Module.retained_canaries(Checkpoints, Rows, Rejected)
        assert not Rejected
        return

    Circuits = Module.retained_canaries(Checkpoints, Rows, Rejected)
    assert Module.blocked_rows(Rows, Circuits, Rejected) == [Rows[2]]
    assert "primary semantic failure" in Rejected[Rows[0]["configuration"]]
    assert "not run" in Rejected[Rows[1]["configuration"]]
    assert Rows[2]["configuration"] not in Rejected


# restarting the owner process must recover only the exact immutable failure evidence
def TestPersistentCanaryCircuit(TmpPath: FilePath) -> None:
    for Action in ("write", "resume", "tamper"):
        Process = RunProcess(
            [PythonExecutable, "-B", str(FilePath(__file__).resolve()), Action, str(TmpPath)],
            cwd=KRoot,
            env={**ProcessEnvironment, "PYTHONPATH": str(KRoot / "re/automation")},
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        assert Process.returncode == 0, (Process.stdout, Process.stderr)


if __name__ == "__main__":
    RunPeer(Arguments[1], FilePath(Arguments[2]).resolve(strict=True))
