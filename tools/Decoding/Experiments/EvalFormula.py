# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction

from tools.Decoding.Experiments.ExactValues import ExactValue
from tools.Decoding.Experiments.FormulaTypes import KFormula


# one evaluator keeps search and independent confirmation semantically identical
def EvalFormula(FormData: KFormula, Values: dict[str, Fraction]) -> Fraction:
    First = Values[FormData["inputs"][0]]
    if FormData["kind"] in ("identity", "affine"):
        if "scale" not in FormData or "offset" not in FormData:
            raise KeyError("formula requires scale and offset")
        return First * ExactValue(FormData["scale"]) + ExactValue(FormData["offset"])
    Second = Values[FormData["inputs"][1]]
    if FormData["kind"] == "sum":
        return First + Second
    if FormData["kind"] == "product":
        return First * Second
    raise ValueError("unknown formula kind")
