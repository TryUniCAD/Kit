# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.ExactValues import ExactValue


# evidence validation isolates held samples before experimental ranking begins
def PrepareSelect(Request):
    Hypotheses = Request["hypotheses"]
    Candidates = Request["candidates"]
    Holdouts = set(Request.get("holdout_ids", []))
    Observed = Request.get("observations", {})
    Names = [Entry["id"] for Entry in Hypotheses]
    Idents = [Entry["id"] for Entry in Candidates]
    if len(set(Names)) != len(Names) or len(set(Idents)) != len(Idents):
        raise ValueError("duplicate hypothesis or candidate identity")
    if Holdouts.intersection(Observed):
        raise ValueError("holdout cannot be observed during selection")
    Survivors = []
    for Entry in Hypotheses:
        Predictions = Entry["predictions"]
        if any(Ident not in Predictions for Ident in Idents + list(Observed)):
            raise ValueError("incomplete prediction table")
        if all(Predictions[Ident] == Value for Ident, Value in Observed.items()):
            Survivors.append(Entry)
    Remaining = []
    for Entry in Candidates:
        Expense = ExactValue(Entry.get("cost", "1"))
        if Expense <= 0:
            raise ValueError("candidate cost must be positive")
        if Entry["id"] not in Holdouts and Entry["id"] not in Observed:
            Remaining.append((Entry["id"], Expense))
    return Survivors, Remaining
