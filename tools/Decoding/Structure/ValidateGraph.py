# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from typing import cast as CastValue


# malformed research graphs must fail before producing misleading correspondences
def ValidateGraph(Records: object) -> dict[str, dict[str, object]]:
    if not isinstance(Records, list):
        raise ValueError("records must be a list")
    Lookup: dict[str, dict[str, object]] = {}
    for Value in CastValue(list[object], Records):
        if not isinstance(Value, dict):
            raise ValueError("each record must be an object")
        Record = CastValue(dict[str, object], Value)
        Ident = Record.get("id")
        if not isinstance(Ident, str) or not Ident or Ident in Lookup:
            raise ValueError("record ids must be unique nonempty strings")
        _ = ReadRefs(Record)
        _ = ReadOwner(Record)
        Lookup[Ident] = Record
    for Record in Lookup.values():
        Owner = ReadOwner(Record)
        Targets = ReadRefs(Record) + ([Owner] if Owner is not None else [])
        if any(Target not in Lookup for Target in Targets):
            raise ValueError("dangling owner or reference")
    return Lookup


# validated links are reused by every graph consumer
def ReadRefs(Record: dict[str, object]) -> list[str]:
    Refers = Record.get("refs", [])
    if not isinstance(Refers, list) or any(
        not isinstance(Value, str) for Value in CastValue(list[object], Refers)
    ):
        raise ValueError("refs must be a list of ids")
    return CastValue(list[str], Refers)


# owner references are optional but never arbitrary objects
def ReadOwner(Record: dict[str, object]) -> str | None:
    Owner = Record.get("owner")
    if Owner is not None and not isinstance(Owner, str):
        raise ValueError("owner must be an id or null")
    return Owner


# graph identities remain stable string keys throughout reduction
def ReadIdent(Record: dict[str, object]) -> str:
    Ident = Record.get("id")
    if not isinstance(Ident, str) or not Ident:
        raise ValueError("record ids must be unique nonempty strings")
    return Ident
