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
def TestFileCli():
    with TemporaryDirectory() as Folder:
        Source = Path(Folder) / "Input.json"
        Target = Path(Folder) / "Output.json"
        Source.write_text(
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
        Source.write_text(dumps({"operation": "unknown"}))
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
