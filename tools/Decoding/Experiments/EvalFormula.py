# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.ExactValues import ExactValue


# one evaluator keeps search and independent confirmation semantically identical
def EvalFormula(Formula, Values):
    First = Values[Formula["inputs"][0]]
    if Formula["kind"] in ("identity", "affine"):
        return First * ExactValue(Formula["scale"]) + ExactValue(Formula["offset"])
    Second = Values[Formula["inputs"][1]]
    if Formula["kind"] == "sum":
        return First + Second
    if Formula["kind"] == "product":
        return First * Second
    raise ValueError("unknown formula kind")
