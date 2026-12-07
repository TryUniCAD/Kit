# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Structure.ValidateGraph import ValidateGraph


# ambiguous value orderings must be rejected before they can create reduction cycles
def ValidateChanges(History, Simplifications):
    Lookup = ValidateGraph(History)
    Changes = Simplifications if Simplifications is not None else []
    SeenKeys = set()
    for Change in Changes:
        if (
            not isinstance(Change, dict)
            or Change.get("feature") not in Lookup
            or not isinstance(Change.get("parameter"), str)
            or not isinstance(Change.get("values"), list)
        ):
            raise ValueError("invalid parameter simplification")
        ChangeKey = (Change["feature"], Change["parameter"])
        if ChangeKey in SeenKeys:
            raise ValueError("duplicate parameter simplification")
        SeenKeys.add(ChangeKey)
    for Record in History:
        if not isinstance(Record.get("params", {}), dict):
            raise ValueError("params must be an object")
    return Changes
