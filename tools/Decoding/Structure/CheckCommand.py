# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads as JsonDecode
from os import environ as Environment
from os.path import (
    isabs as IsAbsolute,
    join as JoinPath,
    realpath as RealPath,
)
from pathlib import Path as FilePath
from typing import cast as CastValue


# a separate operator controlled allowlist authorizes exact predicate commands
def CheckCommand(Command: list[str]) -> None:
    PolicyRoot = Environment.get("KIT_RESEARCH_POLICY_ROOT")
    PolicyName = Environment.get("KIT_RESEARCH_PREDICATE_ALLOWLIST")
    if not PolicyName or not PolicyRoot:
        raise ValueError("predicate allowlist or trusted policy root is not configured")
    if not IsAbsolute(PolicyRoot) or not IsAbsolute(PolicyName):
        raise ValueError("predicate policy paths must be absolute")
    RootPath = RealPath(PolicyRoot)
    PolicyPath = RealPath(PolicyName)
    if PolicyPath == RootPath or not PolicyPath.startswith(JoinPath(RootPath, "")):
        raise ValueError("predicate allowlist must stay inside trusted policy root")
    Policy: object = JsonDecode(FilePath(PolicyPath).read_text(encoding="utf-8"))
    if not isinstance(Policy, list):
        raise ValueError("predicate allowlist must be an array of command arrays")
    Approved = False
    for Entry in CastValue(list[object], Policy):
        if (
            not isinstance(Entry, list)
            or not Entry
            or any(
                not isinstance(Argument, str) or not Argument
                for Argument in CastValue(list[object], Entry)
            )
        ):
            raise ValueError(
                "predicate allowlist entries must be nonempty string arrays"
            )
        if Entry == Command:
            Approved = True
    if not Approved or not FilePath(Command[0]).is_absolute():
        raise ValueError("predicate command is not authorized by the allowlist")
    if FilePath(Command[0]).name.lower() in {
        "sh",
        "bash",
        "zsh",
        "cmd.exe",
        "powershell.exe",
        "pwsh",
        "pwsh.exe",
    }:
        raise ValueError("shell predicates are not allowed")
