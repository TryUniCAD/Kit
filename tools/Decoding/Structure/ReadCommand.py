# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isfinite as IsFinite
from typing import cast as CastValue

from tools.Decoding.Structure.CheckCommand import CheckCommand


# executable and timeout validation precede authorization and process creation
def ReadCommand(Command: object, Timeout: object) -> tuple[list[str], float]:
    if not isinstance(Command, (list, tuple)) or not Command:
        raise ValueError("predicate command and positive timeout required")
    Entries = CastValue(list[object] | tuple[object, ...], Command)
    if any(not isinstance(Argument, str) or not Argument for Argument in Entries):
        raise ValueError("predicate command and positive timeout required")
    if not isinstance(Timeout, (int, float)) or not IsFinite(Timeout) or Timeout <= 0:
        raise ValueError("predicate command and positive timeout required")
    CommandList = CastValue(list[str], list(Entries))
    CheckCommand(CommandList)
    return CommandList, Timeout
