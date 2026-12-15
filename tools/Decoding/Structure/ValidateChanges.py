# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from typing import TypedDict, cast as CastValue

from tools.Decoding.Structure.ValidateGraph import ValidateGraph


# each simplification binds an ordered value list to one feature parameter
class ChangeSpec(TypedDict):
    feature: str
    parameter: str
    values: list[object]


# ambiguous value orderings must be rejected before they can create reduction cycles
def ValidateChanges(
    History: list[dict[str, object]], Simplifications: object
) -> list[ChangeSpec]:
    Lookup = ValidateGraph(History)
    if Simplifications is None:
        Simplifications = []
    if not isinstance(Simplifications, list):
        raise ValueError("invalid parameter simplification")
    Changes: list[ChangeSpec] = []
    SeenKeys: set[tuple[str, str]] = set()
    for Value in CastValue(list[object], Simplifications):
        if not isinstance(Value, dict):
            raise ValueError("invalid parameter simplification")
        Change = CastValue(dict[str, object], Value)
        Feature = Change.get("feature")
        ParamName = Change.get("parameter")
        Values = Change.get("values")
        if (
            not isinstance(Feature, str)
            or Feature not in Lookup
            or not isinstance(ParamName, str)
            or not isinstance(Values, list)
        ):
            raise ValueError("invalid parameter simplification")
        ChangeKey = (Feature, ParamName)
        if ChangeKey in SeenKeys:
            raise ValueError("duplicate parameter simplification")
        SeenKeys.add(ChangeKey)
        Changes.append(
            {
                "feature": Feature,
                "parameter": ParamName,
                "values": CastValue(list[object], Values),
            }
        )
    for Record in History:
        if not isinstance(Record.get("params", {}), dict):
            raise ValueError("params must be an object")
    return Changes
