# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from typing import cast as CastValue


# json objects must have string keys before research commands interpret them
def ReadObject(Value: object) -> dict[str, object]:
    if not isinstance(Value, dict):
        raise ValueError("expected a JSON object")
    RawMap = CastValue(dict[object, object], Value)
    if any(not isinstance(KeyText, str) for KeyText in RawMap):
        raise ValueError("object keys must be strings")
    return CastValue(dict[str, object], RawMap)


# json arrays must be materialized before selecting records
def ReadArray(Value: object) -> list[object]:
    if not isinstance(Value, list):
        raise ValueError("expected a JSON array")
    return CastValue(list[object], Value)


# prediction tables may use any hashable keys in the direct python interface
def ReadMapping(Value: object) -> dict[object, object]:
    if not isinstance(Value, dict):
        raise ValueError("expected a mapping")
    return CastValue(dict[object, object], Value)
