# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps, loads
from subprocess import run, TimeoutExpired
from typing import cast as CastValue

from tools.Decoding.Structure.ReadCommand import ReadCommand


# explicit exit semantics prevent infrastructure failures from becoming reproduction evidence
class CommandOracle:

    # command arguments are passed directly so research executables need no shell interpolation
    def __init__(self, Command: object, Timeout: object = 30) -> None:
        super().__init__()
        self.Command, self.Timeout = ReadCommand(Command, Timeout)

    # failing executions must identify the exact failure being preserved
    def __call__(self, History: object) -> dict[str, object]:
        try:
            Result = run(
                self.Command,
                input=dumps({"history": History}),
                capture_output=True,
                text=True,
                timeout=self.Timeout,
                check=False,
            )
        except (OSError, TimeoutExpired) as Error:
            raise ValueError("predicate execution failed or timed out") from Error
        if Result.returncode == 0:
            return {"failed": False}
        if Result.returncode != 1:
            raise ValueError(f"predicate infrastructure exit {Result.returncode}")
        try:
            RawPayload: object = loads(Result.stdout)
        except ValueError as Error:
            raise ValueError(
                "failing predicate stdout must be signature JSON"
            ) from Error
        if not isinstance(RawPayload, dict):
            raise ValueError("failing predicate requires a nonempty signature")
        Payload = CastValue(dict[str, object], RawPayload)
        Signature = Payload.get("signature")
        if not isinstance(Signature, str) or not Signature:
            raise ValueError("failing predicate requires a nonempty signature")
        return {"failed": True, "signature": Signature}
