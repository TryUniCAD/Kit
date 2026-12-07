# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path as FilePath


# evidence and cache outputs must never overwrite one another during a research run
def CheckPaths(PathValues: tuple[FilePath, ...]) -> None:
    Resolved = tuple(Value.resolve() for Value in PathValues)
    if len(set(Resolved)) != len(Resolved):
        raise ValueError("input output cache and report paths must be distinct")
