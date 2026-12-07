# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from copy import deepcopy


# user supplied value ordering defines simplification without inventing parameter semantics
def ParamCandidates(History, Simplifications):
    for Change in Simplifications:
        for Index, Record in enumerate(History):
            if Record["id"] != Change["feature"]:
                continue
            Params = Record.get("params", {})
            Param = Change["parameter"]
            if Param not in Params:
                continue
            Values = Change["values"]
            Limit = (
                Values.index(Params[Param]) if Params[Param] in Values else len(Values)
            )
            for Value in Values[:Limit]:
                Candidate = deepcopy(History)
                Candidate[Index]["params"][Param] = deepcopy(Value)
                yield Candidate
