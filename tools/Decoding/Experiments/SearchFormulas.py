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
from tools.Decoding.Experiments.EvalFormula import EvalFormula


# finite exact search reports research candidates without claiming vendor proof
def SearchFormulas(Request):
    Inputs = {
        FieldName: FieldType(Value) for FieldName, Value in Request["inputs"].items()
    }
    Target = FieldType(Request["target"])
    Training = ReadSamples(Request["training"], Inputs, Target)
    Holdout = ReadSamples(Request["holdout"], Inputs, Target)
    CheckSamples(Training, Holdout)
    Budget = Request.get("budget", 1000)
    if type(Budget) is not int or Budget < 1:
        raise ValueError("budget must be positive integer")
    Accepted, Rejected, Tested = [], 0, 0
    Truncated = False
    for Formula in GenerateForms(
        Inputs, Target, Request.get("scales", []), Request.get("offsets", ["0"])
    ):
        if Tested == Budget:
            Truncated = True
            break
        Tested += 1
        if not HasVariation(Formula, Training):
            Rejected += 1
            continue
        if not all(
            Target.IsValid(EvalFormula(Formula, Values))
            and EvalFormula(Formula, Values) == Output
            for Ident, Values, Output in Training
        ):
            Rejected += 1
            continue
        if all(
            Target.IsValid(EvalFormula(Formula, Values))
            and EvalFormula(Formula, Values) == Output
            for Ident, Values, Output in Holdout
        ):
            Accepted.append(Formula)
        else:
            Rejected += 1
    return {
        "accepted": Accepted,
        "tested": Tested,
        "rejected": Rejected,
        "budget_exhausted": Truncated,
    }
