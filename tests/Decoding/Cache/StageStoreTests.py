# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Iterator
from dataclasses import replace as Replace
from pathlib import Path as FilePath

from pytest import raises as Raises
from pytest import fixture as Fixture
from tempfile import TemporaryDirectory as TempDirectory

from tools.Decoding.Cache.StageSpec import StageSpec
from tools.Decoding.Cache.StageKey import StageKey
from tools.Decoding.Cache.StageStore import StageStore


# isolated storage keeps cache tests independent from user evidence
@Fixture
def TempPath() -> Iterator[FilePath]:
    with TempDirectory() as FolderName:
        yield FilePath(FolderName)


# real callbacks ensure repeated runs reuse evidence and all dependencies invalidate correctly
def TestCacheReuse(TempPath: FilePath) -> None:
    Store = StageStore(TempPath / "ledger.sqlite")
    SpecValue = StageSpec(
        "align", "tool", "decoder", {"option": 1}, (b"source",), (b"dep",)
    )
    Calls: list[bool] = []

    # callback counts expose unnecessary execution without relying on machine speed
    def Compute() -> bytes:
        Calls.append(True)
        return b"result"

    try:
        assert Store.RunStage(SpecValue, Compute) == b"result"
        assert Store.RunStage(SpecValue, Compute) == b"result"
        for Changed in (
            Replace(SpecValue, ToolVersion="next"),
            Replace(SpecValue, DecoderVersion="next"),
            Replace(SpecValue, Settings={"option": 2}),
            Replace(SpecValue, Sources=(b"changed",)),
            Replace(SpecValue, Dependencies=(b"changed",)),
            Replace(SpecValue, StageName="other"),
        ):
            _ = Store.RunStage(Changed, Compute)
        assert len(Calls) == 7
        assert sum(ReportRow["cache_hits"] for ReportRow in Store.ReadReport()) == 1
    finally:
        Store.CloseStore()


# failed and corrupt artifacts must never become reusable evidence
def TestFailures(TempPath: FilePath) -> None:
    Store = StageStore(TempPath / "ledger.sqlite")
    SpecValue = StageSpec("decode", "tool", "decoder", {})

    # a failing stage represents an interrupted decoder rather than valid empty output
    def Compute() -> bytes:
        raise ValueError("decode failed")

    # recovered stages prove that failures never poison subsequent runs
    def Recover() -> bytes:
        return b"recovered"

    try:
        with Raises(ValueError, match="decode failed"):
            _ = Store.RunStage(SpecValue, Compute)
        _ = Store.RunStage(SpecValue, Recover)
        _ = Store.Ledger.execute("UPDATE artifacts SET payload = ?", (b"corrupt",))
        Store.Ledger.commit()
        with Raises(ValueError, match="decode failed"):
            _ = Store.RunStage(SpecValue, Compute)
        assert Store.Ledger.execute("SELECT COUNT(*) FROM artifacts").fetchone()[0] == 0
        assert Store.RunStage(SpecValue, Recover) == b"recovered"
        assert Store.ReadReport()[0]["failures"] == 2
        assert Store.ReadReport()[0]["cache_hits"] == 0
    finally:
        Store.CloseStore()


# volatile oracle gates need fresh evaluation even when the evidence is unchanged
def TestFreshStages(TempPath: FilePath) -> None:
    StorePath = TempPath / "ledger.sqlite"
    SpecValue = StageSpec("oracle", "tool", "decoder", {})
    Calls: list[bool] = []

    # repeated controls must execute on every request to detect changed oracle health
    def Compute() -> bytes:
        Calls.append(True)
        return b"healthy"

    Store = StageStore(StorePath)
    _ = Store.RunStage(SpecValue, Compute)
    Store.CloseStore()
    Store = StageStore(StorePath)
    try:
        _ = Store.RunStage(SpecValue, Compute)
        _ = Store.RunStage(SpecValue, Compute, IsCacheable=False)
        _ = Store.RunStage(SpecValue, Compute, IsCacheable=False)
        assert len(Calls) == 3
        assert Store.ReadReport()[0]["calls"] == 3
        assert Store.ReadReport()[0]["cache_hits"] == 1
    finally:
        Store.CloseStore()


# canonical settings permit ordering differences but reject ambiguous numeric identities
def TestStageKeys() -> None:
    SpecValue = StageSpec("decode", "tool", "decoder", {"first": 1, "second": 2})
    assert StageKey(SpecValue) == StageKey(
        Replace(SpecValue, Settings={"second": 2, "first": 1})
    )
    with Raises(ValueError):
        _ = StageKey(Replace(SpecValue, ToolVersion=""))
    with Raises(ValueError):
        _ = StageKey(Replace(SpecValue, Settings={"invalid": float("nan")}))
