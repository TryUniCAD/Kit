# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from typing import cast as CastValue


# compact explicit records keep structural assertions independent from storage formats
def MakeRecord(
    Ident: str,
    ClassName: str = "Node",
    Owner: str | None = None,
    Refers: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": Ident,
        "class": ClassName,
        "size": 8,
        "owner": Owner,
        "refs": Refers or [],
    }


# a parameter boundary supplies observable reproduction evidence for reducer tests
def CheckFailure(History: list[dict[str, object]]) -> dict[str, object]:
    Failed = any(ReadValue(Record) >= 2 for Record in History)
    return {"failed": Failed, "signature": "threshold" if Failed else None}


# test evidence uses numeric parameters from the actual reduction input
def ReadValue(Record: dict[str, object]) -> int:
    Params = CastValue(dict[str, object], Record.get("params", {}))
    Value = Params.get("value", 0)
    if not isinstance(Value, int):
        raise ValueError("test parameter must be an integer")
    return Value
