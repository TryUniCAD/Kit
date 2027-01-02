# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from typing import cast as CastValue

# json scalar identifiers are hashable and retain their original value
KIdentity = str | int | float | None


# malformed identifiers must fail before they enter graph or set operations
def ReadIdentity(Value: object) -> KIdentity:
    if Value is None or isinstance(Value, (str, int, float)):
        return Value
    raise ValueError("identity must be a JSON scalar")


# sorting retains the native order and refuses incomparable mixed identities
def SortIdentities(Values: list[KIdentity]) -> list[KIdentity]:
    if all(isinstance(Value, str) for Value in Values):
        return list(sorted(CastValue(list[str], Values)))
    if all(isinstance(Value, (int, float)) for Value in Values):
        return list(sorted(CastValue(list[int | float], Values)))
    if len(Values) < 2:
        return list(Values)
    raise TypeError("identities are not mutually orderable")
