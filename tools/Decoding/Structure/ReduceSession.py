# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from copy import deepcopy
from json import dumps


# oracle calls need one shared budget and cache across every reduction phase
class ReduceSession:

    # injected predicates keep research failure evidence independent of reduction logic
    def __init__(Instance, Predicate, Signature, MaxEvals):
        if not isinstance(Signature, str) or not Signature:
            raise ValueError("failure signature must be a nonempty string")
        if type(MaxEvals) is not int or MaxEvals < 1:
            raise ValueError("max evaluations must be positive")
        Instance.Predicate = Predicate
        Instance.Signature = Signature
        Instance.MaxEvals = MaxEvals
        Instance.Cache = {}
        Instance.Evaluations = 0
        Instance.Exhausted = False

    # budget exhaustion must never masquerade as evidence that failure disappeared
    def IsFailure(Instance, History):
        KeyText = dumps(History, sort_keys=True, allow_nan=False)
        if KeyText in Instance.Cache:
            return Instance.Cache[KeyText]
        if Instance.Evaluations >= Instance.MaxEvals:
            Instance.Exhausted = True
            return False
        Instance.Evaluations += 1
        Result = Instance.Predicate(deepcopy(History))
        if not isinstance(Result, dict) or type(Result.get("failed")) is not bool:
            raise ValueError(
                "predicate must return failed boolean and failure signature"
            )
        if Result["failed"] and not isinstance(Result.get("signature"), str):
            raise ValueError("failing predicate must return a signature")
        Instance.Cache[KeyText] = (
            Result["failed"] and Result.get("signature") == Instance.Signature
        )
        return Instance.Cache[KeyText]
