# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction
from typing import TypedDict

from tools.Decoding.Experiments.ExactValues import ExactValue
from tools.Decoding.Experiments.Identities import KIdentity, ReadIdentity
from tools.Decoding.Experiments.ReadJson import ReadArray, ReadMapping, ReadObject


# hypothesis records carry names and the full prediction table into selection
class Hypothesis(TypedDict):
    id: KIdentity
    predictions: dict[object, object]


# evidence validation isolates held samples before experimental ranking begins
def PrepareSelect(
    Request: dict[str, object],
) -> tuple[list[Hypothesis], list[tuple[KIdentity, Fraction]]]:
    Hypotheses = [
        ReadHypothesis(ReadObject(Value)) for Value in ReadArray(Request["hypotheses"])
    ]
    Candidates = [ReadObject(Value) for Value in ReadArray(Request["candidates"])]
    Holdouts = {
        ReadIdentity(Value) for Value in ReadArray(Request.get("holdout_ids", []))
    }
    Observed = ReadMapping(Request.get("observations", {}))
    Names = [Entry["id"] for Entry in Hypotheses]
    Idents = [ReadIdentity(Entry["id"]) for Entry in Candidates]
    if len(set(Names)) != len(Names) or len(set(Idents)) != len(Idents):
        raise ValueError("duplicate hypothesis or candidate identity")
    if Holdouts.intersection(Observed):
        raise ValueError("holdout cannot be observed during selection")
    Survivors: list[Hypothesis] = []
    for Entry in Hypotheses:
        Predictions = Entry["predictions"]
        if any(Ident not in Predictions for Ident in [*Idents, *Observed]):
            raise ValueError("incomplete prediction table")
        if all(Predictions[Ident] == Value for Ident, Value in Observed.items()):
            Survivors.append(Entry)
    Remaining: list[tuple[KIdentity, Fraction]] = []
    for Candidate in Candidates:
        Expense = ExactValue(Candidate.get("cost", "1"))
        if Expense <= 0:
            raise ValueError("candidate cost must be positive")
        Ident = ReadIdentity(Candidate["id"])
        if Ident not in Holdouts and Ident not in Observed:
            Remaining.append((Ident, Expense))
    return Survivors, Remaining


# prediction tables remain arbitrary values for exact equality comparisons
def ReadHypothesis(Record: dict[str, object]) -> Hypothesis:
    return {
        "id": ReadIdentity(Record["id"]),
        "predictions": ReadMapping(Record["predictions"]),
    }
