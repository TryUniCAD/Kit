# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import dataclass as DataClass


# stage identities include every declared dependency so stale evidence cannot be reused
@DataClass(frozen=True)
class StageSpec:
    StageName: str
    ToolVersion: str
    DecoderVersion: str
    Settings: dict[str, object]
    Sources: tuple[bytes, ...] = ()
    Dependencies: tuple[bytes, ...] = ()
