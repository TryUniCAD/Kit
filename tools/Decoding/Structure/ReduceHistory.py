# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Structure.ValidateGraph import ValidateGraph
from tools.Decoding.Structure.PruneHistory import PruneHistory
from tools.Decoding.Structure.MinimizeRun import MinimizeRun
from tools.Decoding.Structure.ValidateChanges import ValidateChanges
from tools.Decoding.Structure.ReduceSession import ReduceSession


# chunk removal accelerates reduction while final singleton checks certify local minimality
def ReduceHistory(History, Predicate, Signature, Simplifications=None, MaxEvals=1000):
    Changes = ValidateChanges(History, Simplifications)
    Session = ReduceSession(Predicate, Signature, MaxEvals)
    if not Session.IsFailure(History):
        raise ValueError(
            "initial history does not reproduce the requested failure signature"
        )
    Current = PruneHistory(History, [])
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
