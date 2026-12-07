# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from dataclasses import dataclass as DataClass

from tools.Decoding.Cache.StageSpec import StageSpec


# executable stage contracts bind declared dependencies to the actual computation inputs
@DataClass(frozen=True)
class StageJob:
    SpecValue: StageSpec
    Compute: Callable[[tuple[bytes, ...]], bytes]
    ParentNames: tuple[str, ...] = ()
    IsCacheable: bool = True
