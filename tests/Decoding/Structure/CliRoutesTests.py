# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from json import dumps, loads
from os import environ, name as OsName
from pathlib import Path
from subprocess import CompletedProcess, run
from sys import executable
from tempfile import TemporaryDirectory
from unittest import TestCase


from tests.Decoding.Structure.StructureCases import MakeRecord


# focused cases isolate one research contract for independent verification
class CliRoutesTests(TestCase):

    # both cli routes must consume archived json and emit machine readable results
    def TestCliRoutes(self) -> None:
        with TemporaryDirectory() as Folder:
            InputPath = Path(Folder) / "input.json"
            OutputPath = Path(Folder) / "output.json"
            _ = InputPath.write_text(dumps([MakeRecord("entry")]))
            BaseArgs = [
                executable,
                "-m",
                "tools.Decoding.Structure.RunStructure",
                "--workspace",
                Folder,
            ]
            Result = run(
                BaseArgs
                + [
                    "align",
                    "--left",
                    str(InputPath),
                    "--right",
                    str(InputPath),
                    "--output",
                    str(OutputPath),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(Result.returncode, 0, Result.stderr)
            self.assertEqual(
                loads(OutputPath.read_text())["matches"], {"entry": "entry"}
            )
            OutputPath.unlink()
            _ = InputPath.write_text(
                dumps(
                    {
                        "history": [{"id": "failure", "params": {"depth": 2}}],
                        "simplifications": [
                            {
                                "feature": "failure",
                                "parameter": "depth",
                                "values": [1, 2],
                            }
                        ],
                    }
                )
            )
            ScriptPath = Path(Folder) / "predicate.py"
            _ = ScriptPath.write_text(
                'import sys,json; value=json.load(sys.stdin); print(json.dumps({"signature":"nonempty"})); sys.exit(1 if value["history"] else 0)',
                encoding="utf-8",
            )
            PolicyPath = Path(Folder) / "policy.json"
            _ = PolicyPath.write_text(
                dumps([[executable, str(ScriptPath)]]), encoding="utf-8"
            )
            ProcessEnv = dict(environ)
            ProcessEnv["KIT_RESEARCH_POLICY_ROOT"] = Folder
            ProcessEnv["KIT_RESEARCH_PREDICATE_ALLOWLIST"] = str(PolicyPath)
            Result = run(
                BaseArgs
                + [
                    "reduce",
                    "--input",
                    str(InputPath),
                    "--output",
                    str(OutputPath),
                    "--signature",
                    "nonempty",
                    "--predicate",
                    executable,
                    str(ScriptPath),
                ],
                env=ProcessEnv,
                capture_output=True,
                text=True,
            )
            self.assertEqual(Result.returncode, 0, Result.stderr)
            self.assertEqual(
                loads(OutputPath.read_text())["history"],
                [{"id": "failure", "params": {"depth": 1}}],
            )


# the public process rejects escapes and preserves existing output files
def TestWorkPaths() -> None:
    with TemporaryDirectory() as Folder:
        RootPath = Path(Folder)
        WorkPath = RootPath / "workspace"
        WorkPath.mkdir()
        SourcePath = WorkPath / "input.json"
        _ = SourcePath.write_text(dumps([MakeRecord("entry")]), encoding="utf-8")
        OutsidePath = RootPath / "outside.json"
        _ = OutsidePath.write_text(
            SourcePath.read_text(encoding="utf-8"), encoding="utf-8"
        )
        OutputPath = WorkPath / "output.json"
        BaseArgs = [
            executable,
            "-m",
            "tools.Decoding.Structure.RunStructure",
            "--workspace",
            str(WorkPath),
            "align",
        ]

        # each probe invokes the public cli with a separate input and output
        def Invoke(LeftPath: str, OutputPath: str) -> CompletedProcess[str]:
            return run(
                BaseArgs
                + [
                    "--left",
                    LeftPath,
                    "--right",
                    str(SourcePath),
                    "--output",
                    OutputPath,
                ],
                capture_output=True,
                text=True,
            )

        assert Invoke(str(SourcePath), str(OutputPath)).returncode == 0
        Previous = OutputPath.read_bytes()
        assert Invoke(str(SourcePath), str(OutputPath)).returncode != 0
        assert OutputPath.read_bytes() == Previous
        assert Invoke(str(OutsidePath), str(WorkPath / "other.json")).returncode != 0
        assert Invoke("../outside.json", str(WorkPath / "other.json")).returncode != 0
        assert Invoke(str(SourcePath), str(RootPath / "escape.json")).returncode != 0
        AssertInside(Invoke, WorkPath, SourcePath)
        AssertSibling(Invoke, RootPath, WorkPath, SourcePath)
        LinkPath = WorkPath / "link.json"
        try:
            LinkPath.symlink_to(OutsidePath)
        except OSError:
            return
        assert Invoke(str(LinkPath), str(WorkPath / "other.json")).returncode != 0


# rejected commands do not execute or publish an output
def TestPolicyGate() -> None:
    with TemporaryDirectory() as Folder:
        WorkPath = Path(Folder)
        InputPath = WorkPath / "input.json"
        _ = InputPath.write_text(
            dumps({"history": [{"id": "failure"}]}), encoding="utf-8"
        )
        PolicyPath = WorkPath / "policy.json"
        _ = PolicyPath.write_text(dumps([[executable, "approved"]]), encoding="utf-8")
        OutputPath = WorkPath / "output.json"
        Command = [
            executable,
            "-m",
            "tools.Decoding.Structure.RunStructure",
            "--workspace",
            Folder,
            "reduce",
            "--input",
            str(InputPath),
            "--output",
            str(OutputPath),
            "--signature",
            "failure",
            "--predicate",
            executable,
            "-c",
            "raise RuntimeError('executed')",
        ]
        ProcessEnv = dict(environ)
        _ = ProcessEnv.pop("KIT_RESEARCH_PREDICATE_ALLOWLIST", None)
        _ = ProcessEnv.pop("KIT_RESEARCH_POLICY_ROOT", None)
        Missing = run(Command, env=ProcessEnv, capture_output=True, text=True)
        assert Missing.returncode != 0 and "not configured" in Missing.stderr
        ProcessEnv["KIT_RESEARCH_POLICY_ROOT"] = Folder
        ProcessEnv["KIT_RESEARCH_PREDICATE_ALLOWLIST"] = str(PolicyPath)
        Refused = run(Command, env=ProcessEnv, capture_output=True, text=True)
        assert Refused.returncode != 0 and "not authorized" in Refused.stderr
        assert not OutputPath.exists()


# policy files cannot escape an independently configured trusted root
def TestPolicyRoot() -> None:
    with TemporaryDirectory() as Folder:
        RootPath = Path(Folder)
        Workspace = RootPath / "workspace"
        Workspace.mkdir()
        Trusted = RootPath / "policies"
        Trusted.mkdir()
        Outside = RootPath / "policies-other"
        Outside.mkdir()
        InputPath = Workspace / "input.json"
        _ = InputPath.write_text(
            dumps({"history": [{"id": "failure"}]}), encoding="utf-8"
        )
        PolicyPath = Outside / "allow.json"
        _ = PolicyPath.write_text(dumps([[executable, "-c", "pass"]]), encoding="utf-8")
        OutputPath = Workspace / "output.json"
        Command = [
            executable,
            "-m",
            "tools.Decoding.Structure.RunStructure",
            "--workspace",
            str(Workspace),
            "reduce",
            "--input",
            str(InputPath),
            "--output",
            str(OutputPath),
            "--signature",
            "failure",
            "--predicate",
            executable,
            "-c",
            "pass",
        ]
        ProcessEnv = dict(environ)
        ProcessEnv["KIT_RESEARCH_POLICY_ROOT"] = str(Trusted)
        ProcessEnv["KIT_RESEARCH_PREDICATE_ALLOWLIST"] = str(PolicyPath)
        Result = run(Command, env=ProcessEnv, capture_output=True, text=True)
        assert Result.returncode != 0 and "inside trusted policy root" in Result.stderr
        ProcessEnv["KIT_RESEARCH_PREDICATE_ALLOWLIST"] = str(
            Trusted / ".." / "policies-other" / "allow.json"
        )
        Result = run(Command, env=ProcessEnv, capture_output=True, text=True)
        assert Result.returncode != 0 and "inside trusted policy root" in Result.stderr
        AssertPolicy(Command, ProcessEnv, Trusted, PolicyPath)
        assert not OutputPath.exists()


# sibling roots sharing a prefix cannot be used for reads or writes
def AssertSibling(
    Invoke: Callable[[str, str], CompletedProcess[str]],
    RootPath: Path,
    WorkPath: Path,
    SourcePath: Path,
) -> None:
    Sibling = RootPath / "workspace-other"
    Sibling.mkdir()
    SiblingFile = Sibling / "input.json"
    _ = SiblingFile.write_text(SourcePath.read_text(encoding="utf-8"), encoding="utf-8")
    assert Invoke(str(SiblingFile), str(WorkPath / "other.json")).returncode != 0
    assert Invoke(str(SourcePath), str(Sibling / "output.json")).returncode != 0


# policy symlinks must not lead outside the configured trust root
def AssertPolicy(
    Command: list[str], ProcessEnv: dict[str, str], Trusted: Path, PolicyPath: Path
) -> None:
    LinkPath = Trusted / "link.json"
    try:
        LinkPath.symlink_to(PolicyPath)
    except OSError:
        return
    LinkEnv = dict(ProcessEnv)
    LinkEnv["KIT_RESEARCH_PREDICATE_ALLOWLIST"] = str(LinkPath)
    Result = run(Command, env=LinkEnv, capture_output=True, text=True)
    assert Result.returncode != 0 and "inside trusted policy root" in Result.stderr


# nested relative paths and internal aliases remain legitimate workspace inputs
def AssertInside(
    Invoke: Callable[[str, str], CompletedProcess[str]],
    WorkPath: Path,
    SourcePath: Path,
) -> None:
    Nested = WorkPath / "nested files"
    Nested.mkdir()
    InputPath = Nested / "input.json"
    _ = InputPath.write_text(SourcePath.read_text(encoding="utf-8"), encoding="utf-8")
    Result = Invoke("nested files/input.json", "nested files/output.json")
    assert Result.returncode == 0, Result.stderr
    if OsName == "nt":
        Result = Invoke(str(InputPath).swapcase(), str(Nested / "case.json"))
        assert Result.returncode == 0, Result.stderr
    LinkPath = WorkPath / "internal.json"
    try:
        LinkPath.symlink_to(InputPath)
    except OSError:
        return
    Result = Invoke(str(LinkPath), str(Nested / "linked.json"))
    assert Result.returncode == 0, Result.stderr
