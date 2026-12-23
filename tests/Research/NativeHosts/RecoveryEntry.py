# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from json import dumps as DumpJson
from os import _exit as ExitProcess
from pathlib import Path as FilePath
from runpy import run_path as RunScript
from sys import argv as KArguments, path as KImportPaths


# process restarts must exercise durable state and actual operating system lock release
def RunRecovery() -> None:
    RootPath = FilePath(KArguments[1])
    KImportPaths.insert(0, str(RootPath / "re/automation"))
    Store = RunScript(str(RootPath / "re/automation/NativeAcceptance/RemoteStore.py"))
    Request = {"run_id": "a" * 64, "revision": "b" * 40, "application": "solidworks"}
    if len(KArguments) > 3:
        if KArguments[3] == "output":
            Request["run_id"] = "c" * 64
        elif KArguments[3] == "revision":
            Request["revision"] = "d" * 40
        elif KArguments[3] == "application":
            Request["application"] = "fusion"
    with Store["StoredRun"](Request) as (Directory, IsRecorded):
        if KArguments[2] == "unstate":
            (Directory / "State.json").unlink()
            ExitProcess(7)
        if KArguments[2] == "interrupt":
            ExitProcess(7)
        if not IsRecorded:
            _ = (Directory / "Report.json").write_text(
                DumpJson({"status": "api_unavailable"}), encoding="utf-8"
            )
            Store["RecordRun"](Directory)
        print(DumpJson({"recorded": IsRecorded, "directory": str(Directory)}))


if __name__ == "__main__":
    RunRecovery()
