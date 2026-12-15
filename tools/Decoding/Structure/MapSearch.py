# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from collections.abc import Iterator


# explicit search state avoids recursion limits and makes incomplete enumeration observable
class MapSearch:

    # separate search bookkeeping keeps alignment evidence independent of exploration mechanics
    def __init__(
        self, Order: list[str], Choices: dict[str, list[str]], MaxStates: int
    ) -> None:
        super().__init__()
        self.Order = Order
        self.Choices = Choices
        self.MaxStates = MaxStates
        self.States = 0
        self.Complete = False
        self.BestCount = 0

    # bounded deterministic enumeration supports inserted objects and ambiguous partial mappings
    def __iter__(self) -> Iterator[dict[str, str]]:
        Pending: list[tuple[int, dict[str, str]]] = [(0, {})]
        while Pending and self.States < self.MaxStates:
            Index, Mapping = Pending.pop()
            self.States += 1
            if len(Mapping) + len(self.Order) - Index < self.BestCount:
                continue
            if Index == len(self.Order):
                self.BestCount = max(self.BestCount, len(Mapping))
                yield Mapping
                continue
            Ident = self.Order[Index]
            Pending.append((Index + 1, dict(Mapping)))
            for Target in reversed(self.Choices[Ident]):
                if Target not in Mapping.values():
                    Pending.append((Index + 1, {**Mapping, Ident: Target}))
        self.Complete = not Pending
