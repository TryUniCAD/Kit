# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path as FilePath
from tempfile import TemporaryDirectory as TempDirectory

from pytest import raises as Raises

from tools.Decoding.Cache.RunStages import RunStages
from tools.Decoding.Cache.StageJob import StageJob
from tools.Decoding.Cache.StageSpec import StageSpec
from tools.Decoding.Cache.StageStore import StageStore


# real dependency outputs ensure graph caching invalidates transitively rather than only by stage name
def TestGraphCache():
    Calls = []

    # visible execution counts avoid unreliable timing assertions across machines
    def Compute(Inputs: tuple[bytes, ...]) -> bytes:
        Calls.append(Inputs)
        return b"".join(Inputs) + b"!"

    with TempDirectory() as FolderName:
        Store = StageStore(FilePath(FolderName) / "ledger.sqlite")
        try:
            Child = StageJob(
                StageSpec("child", "tool", "decoder", {}), Compute, ("root",)
            )
            RootStage = StageJob(
                StageSpec("root", "tool", "decoder", {}, (b"first",)), Compute
            )
            assert RunStages(Store, (Child, RootStage))["child"] == b"first!!"
            RunStages(Store, (RootStage, Child))
            assert len(Calls) == 2
            Changed = StageJob(
                StageSpec("root", "tool", "decoder", {}, (b"next",)), Compute
            )
            assert RunStages(Store, (Child, Changed))["child"] == b"next!!"
            assert len(Calls) == 4
            Missing = StageJob(Child.SpecValue, Compute, ("missing",))
            Cyclic = StageJob(RootStage.SpecValue, Compute, ("child",))
            for BadPlan in ((RootStage, RootStage), (Missing,), (Child, Cyclic)):
                with Raises(ValueError):
                    RunStages(Store, BadPlan)
            assert len(Calls) == 4
        finally:
            Store.CloseStore()
