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
from tools.Decoding.Experiments.Identities import (
    KIdentity,
    ReadIdentity,
    SortIdentities,
)
from tools.Decoding.Experiments.ReadJson import ReadArray, ReadObject


# normalized features retain exact costs and dependency identities
class FeatureInfo(TypedDict):
    dependencies: list[KIdentity]
    cost: Fraction
    open_flags: int


# malformed graphs must not silently distort research priorities
def FeatureGraph(
    Request: dict[str, object],
) -> tuple[
    dict[KIdentity, FeatureInfo], dict[KIdentity, set[KIdentity]], set[KIdentity]
]:
    Records = [ReadObject(Value) for Value in ReadArray(Request["features"])]
    Features: dict[KIdentity, FeatureInfo] = {}
    for Record in Records:
        Ident = ReadIdentity(Record["id"])
        Expense = ExactValue(Record["cost"])
        Flags = Record.get("open_flags", 0)
        if Expense <= 0 or type(Flags) is not int or Flags < 0:
            raise ValueError("cost must be positive and flags nonnegative")
        Features[Ident] = {
            "dependencies": [
                ReadIdentity(Value) for Value in ReadArray(Record["dependencies"])
            ],
            "cost": Expense,
            "open_flags": Flags,
        }
    if len(Features) != len(Records):
        raise ValueError("duplicate feature identity")
    Closure: dict[KIdentity, set[KIdentity]] = {}
    Pending = set(Features)
    while Pending:
        Ready = SortIdentities(
            [
                FieldName
                for FieldName in Pending
                if set(Features[FieldName]["dependencies"]) <= Closure.keys()
            ]
        )
        if not Ready:
            raise ValueError("cyclic graph or unknown dependency")
        for FieldName in Ready:
            Parents = Features[FieldName]["dependencies"]
            Closure[FieldName] = {FieldName}.union(
                *(Closure[Parent] for Parent in Parents)
            )
            Pending.remove(FieldName)
    Completed = {
        ReadIdentity(Value) for Value in ReadArray(Request.get("completed", []))
    }
    if not Completed <= Features.keys():
        raise ValueError("unknown completed feature")
    if any(not Closure[FieldName] <= Completed for FieldName in Completed):
        raise ValueError("completed features must include their dependencies")
    return Features, Closure, Completed
