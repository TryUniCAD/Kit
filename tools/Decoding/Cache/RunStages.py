# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import replace as Replace
from functools import partial as Partial

from tools.Decoding.Cache.StageJob import StageJob
from tools.Decoding.Cache.SortStages import SortStages
from tools.Decoding.Cache.StageStore import StageStore


# dependency outputs automatically invalidate downstream artifacts when upstream evidence changes
def RunStages(Store: StageStore, StageJobs: tuple[StageJob, ...]) -> dict[str, bytes]:
    Results: dict[str, bytes] = {}
    for Stage in SortStages(StageJobs):
        Parents = tuple(Results[StageName] for StageName in Stage.ParentNames)
        SpecValue = Replace(
            Stage.SpecValue, Dependencies=Stage.SpecValue.Dependencies + Parents
        )
        Results[SpecValue.StageName] = Store.RunStage(
            SpecValue,
            Partial(Stage.Compute, SpecValue.Sources + SpecValue.Dependencies),
            IsCacheable=Stage.IsCacheable,
        )
    return Results
