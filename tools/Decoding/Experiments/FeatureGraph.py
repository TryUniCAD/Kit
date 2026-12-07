# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.ExactValues import ExactValue


# malformed graphs must not silently distort research priorities
def FeatureGraph(Request):
    Features = {Entry["id"]: Entry for Entry in Request["features"]}
    if len(Features) != len(Request["features"]):
        raise ValueError("duplicate feature identity")
    Closure = {}
    Pending = set(Features)
    while Pending:
        Ready = sorted(
            FieldName
            for FieldName in Pending
            if set(Features[FieldName]["dependencies"]) <= Closure.keys()
        )
        if not Ready:
            raise ValueError("cyclic graph or unknown dependency")
        for FieldName in Ready:
            Entry = Features[FieldName]
            Expense = ExactValue(Entry["cost"])
            Flags = Entry.get("open_flags", 0)
            if Expense <= 0 or type(Flags) is not int or Flags < 0:
                raise ValueError("cost must be positive and flags nonnegative")
            Closure[FieldName] = {FieldName}.union(
                *(Closure[Parent] for Parent in Entry["dependencies"])
            )
            Pending.remove(FieldName)
    Completed = set(Request.get("completed", []))
    if not Completed <= Features.keys():
        raise ValueError("unknown completed feature")
    if any(not Closure[FieldName] <= Completed for FieldName in Completed):
        raise ValueError("completed features must include their dependencies")
    return Features, Closure, Completed
