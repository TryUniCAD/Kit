# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps, loads
from math import isfinite as IsFinite
from subprocess import run, TimeoutExpired

from tools.Decoding.Structure.CheckCommand import CheckCommand


# explicit exit semantics prevent infrastructure failures from becoming reproduction evidence
class CommandOracle:

    # command arguments are passed directly so research executables need no shell interpolation
    def __init__(Instance, Command, Timeout=30):
        if (
            not isinstance(Command, (list, tuple))
            or not Command
            or any(
                not isinstance(Argument, str) or not Argument for Argument in Command
            )
            or not isinstance(Timeout, (int, float))
            or not IsFinite(Timeout)
            or Timeout <= 0
        ):
            raise ValueError("predicate command and positive timeout required")
        CheckCommand(list(Command))
        Instance.Command = list(Command)
        Instance.Timeout = Timeout

    # failing executions must identify the exact failure being preserved
    def __call__(Instance, History):
        try:
            Result = run(
                Instance.Command,
                input=dumps({"history": History}),
                capture_output=True,
                text=True,
                timeout=Instance.Timeout,
                check=False,
            )
        except (OSError, TimeoutExpired) as Error:
            raise ValueError("predicate execution failed or timed out") from Error
        if Result.returncode == 0:
            return {"failed": False}
        if Result.returncode != 1:
            raise ValueError(f"predicate infrastructure exit {Result.returncode}")
        try:
            Payload = loads(Result.stdout)
        except ValueError as Error:
            raise ValueError(
                "failing predicate stdout must be signature JSON"
            ) from Error
        if (
            not isinstance(Payload, dict)
            or not isinstance(Payload.get("signature"), str)
            or not Payload["signature"]
        ):
            raise ValueError("failing predicate requires a nonempty signature")
        return {"failed": True, "signature": Payload["signature"]}
