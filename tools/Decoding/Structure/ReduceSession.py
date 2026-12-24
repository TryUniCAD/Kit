# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from copy import deepcopy
from json import dumps

from tools.Decoding.Structure.IsReproduced import IsReproduced


# oracle calls need one shared budget and cache across every reduction phase
class ReduceSession:

    # injected predicates keep research failure evidence independent of reduction logic
    def __init__(
        self,
        Predicate: Callable[[list[dict[str, object]]], object],
        Signature: object,
        MaxEvals: object,
    ) -> None:
        super().__init__()
        if not isinstance(Signature, str) or not Signature:
            raise ValueError("failure signature must be a nonempty string")
        if type(MaxEvals) is not int or MaxEvals < 1:
            raise ValueError("max evaluations must be positive")
        self.Predicate = Predicate
        self.Signature = Signature
        self.MaxEvals = MaxEvals
        self.Cache: dict[str, bool] = {}
        self.Evaluations = 0
        self.Exhausted = False

    # callers must observe exhaustion after each predicate invocation
    def IsExhausted(self) -> bool:
        return self.Exhausted

    # budget exhaustion must never masquerade as evidence that failure disappeared
    def IsFailure(self, History: list[dict[str, object]]) -> bool:
        KeyText = dumps(History, sort_keys=True, allow_nan=False)
        if KeyText in self.Cache:
            return self.Cache[KeyText]
        if self.Evaluations >= self.MaxEvals:
            self.Exhausted = True
            return False
        self.Evaluations += 1
        RawResult = self.Predicate(deepcopy(History))
        self.Cache[KeyText] = IsReproduced(RawResult, self.Signature)
        return self.Cache[KeyText]
