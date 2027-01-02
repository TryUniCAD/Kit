# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from pathlib import Path as FilePath
from uuid import uuid4 as NewIdentity

from tools.Decoding.Cache.OpenLedger import OpenLedger
from tools.Decoding.Cache.RunStored import RunStored
from tools.Decoding.Cache.StageReport import ReportRow, StageReport
from tools.Decoding.Cache.StageSpec import StageSpec


# shared evidence storage avoids recomputing deterministic stages while preserving failure visibility
class StageStore:

    # explicit lifetime avoids leaking database handles during repeated research runs
    def __init__(self, StorePath: FilePath) -> None:
        super().__init__()
        self.Ledger = OpenLedger(StorePath)
        self.Invocation = str(NewIdentity())

    # callers can release locks before replacing temporary research directories
    def CloseStore(self) -> None:
        self.Ledger.close()

    # public measurements make cache effectiveness inspectable by the scheduler
    def ReadReport(self) -> tuple[ReportRow, ...]:
        return StageReport(self.Ledger, self.Invocation)

    # verified bytes alone may bypass an expensive deterministic stage
    def RunStage(
        self,
        StageInfo: StageSpec,
        Compute: Callable[[], bytes],
        *,
        IsCacheable: bool = True,
    ) -> bytes:
        return RunStored(self.Ledger, self.Invocation, StageInfo, Compute, IsCacheable)
