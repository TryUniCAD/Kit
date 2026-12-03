# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from pathlib import Path as FilePath
from runpy import run_path as RunScript
from sys import argv as KArguments, path as KImportPaths


# process coverage runs the research client through an actual child transport with bounded evidence
def RunTransport() -> None:
    RootPath = FilePath(KArguments[1])
    KImportPaths.insert(0, str(RootPath / "re/automation"))
    Namespace = RunScript(
        str(RootPath / "re/automation/NativeAcceptance/RemoteBatch.py")
    )
    Reply = Namespace["RemoteBatch"](
        RootPath, "solidworks", [], FilePath(KArguments[2])
    )
    assert Reply is not None


if __name__ == "__main__":
    RunTransport()
