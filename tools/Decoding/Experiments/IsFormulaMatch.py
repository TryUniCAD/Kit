# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.EvalFormula import EvalFormula
from tools.Decoding.Experiments.FieldTypes import FieldType
from tools.Decoding.Experiments.FormulaTypes import KFormula, KSample


# each formula evaluation should occur only once before rejecting its first counterexample
def IsFormulaMatch(
    FormData: KFormula, Samples: list[KSample], Target: FieldType
) -> bool:
    for _, Values, Output in Samples:
        Predicted = EvalFormula(FormData, Values)
        if not Target.IsValid(Predicted) or Predicted != Output:
            return False
    return True
