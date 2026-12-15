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
