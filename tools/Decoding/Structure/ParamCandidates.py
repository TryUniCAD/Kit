# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Iterator
from copy import deepcopy
from typing import cast as CastValue

from tools.Decoding.Structure.ValidateChanges import ChangeSpec


# user supplied value ordering defines simplification without inventing parameter semantics
def ParamCandidates(
    History: list[dict[str, object]], Simplifications: list[ChangeSpec]
) -> Iterator[list[dict[str, object]]]:
    for Change in Simplifications:
        for Index, Record in enumerate(History):
            if Record["id"] != Change["feature"]:
                continue
            RawParams = Record.get("params", {})
            if not isinstance(RawParams, dict):
                raise ValueError("params must be an object")
            Params = CastValue(dict[str, object], RawParams)
            Param = Change["parameter"]
            if Param not in Params:
                continue
            Values = Change["values"]
            Limit = (
                Values.index(Params[Param]) if Params[Param] in Values else len(Values)
            )
            for Value in Values[:Limit]:
                Candidate = deepcopy(History)
                ChangedParams = CastValue(dict[str, object], Candidate[Index]["params"])
                ChangedParams[Param] = deepcopy(Value)
                yield Candidate
