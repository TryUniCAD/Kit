# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from typing import cast as CastValue

from tools.Decoding.Structure.PruneHistory import PruneHistory
from tools.Decoding.Structure.MinimizeRun import MinimizeRun
from tools.Decoding.Structure.ValidateChanges import ValidateChanges
from tools.Decoding.Structure.ReduceSession import ReduceSession
from tools.Decoding.Structure.ValidateGraph import ValidateGraph


# chunk removal accelerates reduction while final singleton checks certify local minimality
def ReduceHistory(
    History: object,
    Predicate: Callable[[list[dict[str, object]]], object],
    Signature: object,
    Simplifications: object = None,
    MaxEvals: object = 1000,
) -> dict[str, object]:
    _ = ValidateGraph(History)
    Records = CastValue(list[dict[str, object]], History)
    Changes = ValidateChanges(Records, Simplifications)
    Session = ReduceSession(Predicate, Signature, MaxEvals)
    if not Session.IsFailure(Records):
        raise ValueError(
            "initial history does not reproduce the requested failure signature"
        )
    Current = PruneHistory(Records, [])
    Current = MinimizeRun(Current, Changes, Session)
    return {
        "history": Current,
        "signature": Signature,
        "evaluations": Session.Evaluations,
        "budget_exhausted": Session.Exhausted,
        "minimality": (
            "unknown"
            if Session.Exhausted
            else "one_minimal_under_dependency_closed_removals_and_supplied_simplifications"
        ),
    }
