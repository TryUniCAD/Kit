# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Cache.StageJob import StageJob
from tools.Decoding.Cache.StageKey import StageKey


# complete graph validation avoids executing partial plans with broken dependency declarations
def SortStages(StageJobs: tuple[StageJob, ...]) -> tuple[StageJob, ...]:
    StageMap = {Stage.SpecValue.StageName: Stage for Stage in StageJobs}
    if len(StageMap) != len(StageJobs):
        raise ValueError("duplicate stage names")
    for Stage in StageJobs:
        _ = StageKey(Stage.SpecValue)
        if len(set(Stage.ParentNames)) != len(Stage.ParentNames):
            raise ValueError("duplicate stage dependencies")
        if set(Stage.ParentNames) - StageMap.keys():
            raise ValueError("missing stage dependency")
    Ordered: list[StageJob] = []
    Pending = dict(StageMap)
    while Pending:
        ReadyNames = sorted(
            StageName
            for StageName, Stage in Pending.items()
            if not set(Stage.ParentNames) & Pending.keys()
        )
        if not ReadyNames:
            raise ValueError("cyclic stage dependencies")
        for StageName in ReadyNames:
            Ordered.append(Pending.pop(StageName))
    return tuple(Ordered)
