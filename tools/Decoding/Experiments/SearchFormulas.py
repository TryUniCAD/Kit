# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.CheckSamples import CheckSamples
from tools.Decoding.Experiments.ReadSamples import ReadSamples
from tools.Decoding.Experiments.HasVariation import HasVariation
from tools.Decoding.Experiments.FieldTypes import FieldType
from tools.Decoding.Experiments.FormulaLibrary import GenerateForms
from tools.Decoding.Experiments.IsFormulaMatch import IsFormulaMatch
from tools.Decoding.Experiments.FormulaTypes import KFormula, SearchResult
from tools.Decoding.Experiments.ReadJson import ReadArray, ReadObject


# finite exact search reports research candidates without claiming vendor proof
def SearchFormulas(Request: dict[str, object]) -> SearchResult:
    Inputs = {
        FieldName: FieldType(ReadObject(Value))
        for FieldName, Value in ReadObject(Request["inputs"]).items()
    }
    Target = FieldType(ReadObject(Request["target"]))
    Training = ReadSamples(
        [ReadObject(Value) for Value in ReadArray(Request["training"])], Inputs, Target
    )
    Holdout = ReadSamples(
        [ReadObject(Value) for Value in ReadArray(Request["holdout"])], Inputs, Target
    )
    CheckSamples(Training, Holdout)
    Budget = Request.get("budget", 1000)
    if type(Budget) is not int or Budget < 1:
        raise ValueError("budget must be positive integer")
    Accepted: list[KFormula] = []
    Rejected, Tested = 0, 0
    Truncated = False
    for Formula in GenerateForms(
        Inputs,
        Target,
        [ReadObject(Value) for Value in ReadArray(Request.get("scales", []))],
        ReadArray(Request.get("offsets", ["0"])),
    ):
        if Tested == Budget:
            Truncated = True
            break
        Tested += 1
        if not HasVariation(Formula, Training):
            Rejected += 1
            continue
        if not IsFormulaMatch(Formula, Training, Target):
            Rejected += 1
            continue
        if IsFormulaMatch(Formula, Holdout, Target):
            Accepted.append(Formula)
        else:
            Rejected += 1
    return {
        "accepted": Accepted,
        "tested": Tested,
        "rejected": Rejected,
        "budget_exhausted": Truncated,
    }
