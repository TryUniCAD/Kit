# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps, loads
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory
from pathlib import Path


# file based invocation must remain usable without package installation or vendor software
def TestFileCli() -> None:
    with TemporaryDirectory() as Folder:
        Source = Path(Folder) / "Input.json"
        Target = Path(Folder) / "Output.json"
        _ = Source.write_text(
            dumps({"operation": "prioritize", "features": [], "documents": []})
        )
        Result = run(
            [
                executable,
                "-m",
                "tools.Decoding.Experiments.RunExperiments",
                "--input",
                str(Source),
                "--output",
                str(Target),
            ],
            capture_output=True,
            text=True,
        )
        assert Result.returncode == 0, Result.stderr
        assert loads(Target.read_text()) == {"ranked": []}
        _ = Source.write_text(dumps({"operation": "unknown"}))
        Result = run(
            [
                executable,
                "-m",
                "tools.Decoding.Experiments.RunExperiments",
                "--input",
                str(Source),
                "--output",
                str(Target),
            ],
            capture_output=True,
            text=True,
        )
        assert Result.returncode == 2
        assert loads(Target.read_text()) == {"ranked": []}
        assert "UnboundLocalError" not in Result.stderr


# the formula process decodes typed bytes and rejects invalid widths
def TestFormulaCli() -> None:
    with TemporaryDirectory() as Folder:
        Source = Path(Folder) / "Input.json"
        Target = Path(Folder) / "Output.json"
        Field = {"width": 16, "signed": False, "endian": "little", "unit": "mm"}
        Request = {
            "operation": "formulas",
            "inputs": {"length": Field},
            "target": Field,
            "training": [
                {
                    "id": str(Value),
                    "inputs": {"length": {"hex": f"{Value:02x}00"}},
                    "output": Value,
                }
                for Value in (1, 2, 3)
            ],
            "holdout": [
                {"id": "held", "inputs": {"length": {"hex": "0400"}}, "output": 4}
            ],
        }
        _ = Source.write_text(dumps(Request), encoding="utf-8")
        Command = [
            executable,
            "-m",
            "tools.Decoding.Experiments.RunExperiments",
            "--input",
            str(Source),
            "--output",
            str(Target),
        ]
        Result = run(Command, capture_output=True, text=True)
        assert Result.returncode == 0, Result.stderr
        assert loads(Target.read_text(encoding="utf-8"))["accepted"]
        BadRequest = {
            **Request,
            "training": [
                {"id": "bad", "inputs": {"length": {"hex": "01"}}, "output": 1}
            ],
        }
        _ = Source.write_text(dumps(BadRequest), encoding="utf-8")
        Invalid = run(Command, capture_output=True, text=True)
        assert Invalid.returncode == 2 and "byte width mismatch" in Invalid.stderr


# selection keeps held samples out and retains numeric hypothesis identities
def TestSelectCli() -> None:
    with TemporaryDirectory() as Folder:
        Source = Path(Folder) / "Input.json"
        Target = Path(Folder) / "Output.json"
        Request = {
            "operation": "select",
            "hypotheses": [
                {"id": 2, "predictions": {"a": 1, "b": 1}},
                {"id": 1, "predictions": {"a": 2, "b": 2}},
            ],
            "candidates": [{"id": "a"}, {"id": "b"}],
            "holdout_ids": ["b"],
        }
        _ = Source.write_text(dumps(Request), encoding="utf-8")
        Result = run(
            [
                executable,
                "-m",
                "tools.Decoding.Experiments.RunExperiments",
                "--input",
                str(Source),
                "--output",
                str(Target),
            ],
            capture_output=True,
            text=True,
        )
        assert Result.returncode == 0, Result.stderr
        Output = loads(Target.read_text(encoding="utf-8"))
        assert Output["survivors"] == [1, 2]
        assert Output["selected"] == [{"id": "a", "disagreement_pairs": 1, "cost": "1"}]


# numeric feature identifiers retain dependency ordering through the public process
def TestRankCli() -> None:
    with TemporaryDirectory() as Folder:
        Source = Path(Folder) / "Input.json"
        Target = Path(Folder) / "Output.json"
        Request: dict[str, object] = {
            "operation": "prioritize",
            "features": [
                {"id": 1, "dependencies": [], "cost": 2},
                {"id": 2, "dependencies": [1], "cost": 1},
            ],
            "documents": [{"id": 4, "requires": [2], "weight": 6}],
        }
        _ = Source.write_text(dumps(Request), encoding="utf-8")
        Result = run(
            [
                executable,
                "-m",
                "tools.Decoding.Experiments.RunExperiments",
                "--input",
                str(Source),
                "--output",
                str(Target),
            ],
            capture_output=True,
            text=True,
        )
        assert Result.returncode == 0, Result.stderr
        assert loads(Target.read_text(encoding="utf-8"))["ranked"] == [
            {"id": 1, "score": "3", "weighted_documents": "6", "documents": [4]}
        ]
