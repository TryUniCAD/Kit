# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# malformed research graphs must fail before producing misleading correspondences
def ValidateGraph(Records):
    if not isinstance(Records, list):
        raise ValueError("records must be a list")
    Lookup = {}
    for Record in Records:
        if not isinstance(Record, dict):
            raise ValueError("each record must be an object")
        Ident = Record.get("id")
        if not isinstance(Ident, str) or not Ident or Ident in Lookup:
            raise ValueError("record ids must be unique nonempty strings")
        Refers = Record.get("refs", [])
        Owner = Record.get("owner")
        if not isinstance(Refers, list) or any(
            not isinstance(Value, str) for Value in Refers
        ):
            raise ValueError("refs must be a list of ids")
        if Owner is not None and not isinstance(Owner, str):
            raise ValueError("owner must be an id or null")
        Lookup[Ident] = Record
    for Record in Records:
        Targets = Record.get("refs", []) + (
            [Record["owner"]] if Record.get("owner") is not None else []
        )
        if any(Target not in Lookup for Target in Targets):
            raise ValueError("dangling owner or reference")
    return Lookup
