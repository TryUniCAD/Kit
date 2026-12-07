# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# explicit search state avoids recursion limits and makes incomplete enumeration observable
class MapSearch:

    # separate search bookkeeping keeps alignment evidence independent of exploration mechanics
    def __init__(Instance, Order, Choices, MaxStates):
        Instance.Order = Order
        Instance.Choices = Choices
        Instance.MaxStates = MaxStates
        Instance.States = 0
        Instance.Complete = False
        Instance.BestCount = 0

    # bounded deterministic enumeration supports inserted objects and ambiguous partial mappings
    def __iter__(Instance):
        Pending = [(0, {})]
        while Pending and Instance.States < Instance.MaxStates:
            Index, Mapping = Pending.pop()
            Instance.States += 1
            if len(Mapping) + len(Instance.Order) - Index < Instance.BestCount:
                continue
            if Index == len(Instance.Order):
                Instance.BestCount = max(Instance.BestCount, len(Mapping))
                yield Mapping
                continue
            Ident = Instance.Order[Index]
            Pending.append((Index + 1, dict(Mapping)))
            for Target in reversed(Instance.Choices[Ident]):
                if Target not in Mapping.values():
                    Pending.append((Index + 1, {**Mapping, Ident: Target}))
        Instance.Complete = not Pending
