# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from importlib import import_module as ImportModule
from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import argv as Arguments, executable as PythonBinary, path as ModulePaths
from typing import Any as AnyValue

# the process imports the actual checkout SDK rather than an installed reader
KRepoRoot = FilePath(__file__).resolve().parents[4]


# corrupted immutable cache objects must fail before any cached decode can be reused
def InspectCorrupt(
    Recovery: AnyValue, Cache: AnyValue, Content: bytes, NameValue: str
) -> bool:
    Saved = Recovery.db.execute(
        "SELECT artifact FROM failure_cache WHERE stage='public_decode_document'"
    ).fetchone()[0]
    _ = Recovery.objects.path(Saved).write_bytes(b"corrupt cached metadata")
    try:
        Cache.decode(
            Content,
            "solidworks",
            NameValue,
            None,
            {"probe": "corrupt"},
        )
    except ValueError:
        Rejected = True
    else:
        Rejected = False
    return Rejected


# a fresh process exercises the public reader, immutable artifact store and durable ledger
def RunCacheProbe(StorePath: FilePath) -> None:
    ModulePaths[:0] = [str(KRepoRoot / "re/automation"), str(KRepoRoot / "src")]
    LedgerType = ImportModule("Ledger").Ledger
    RecoveryType = ImportModule("FailureRecovery.Store").RecoveryStore
    CacheType = ImportModule("FailureRecovery.DecodeCache").DecodeCache
    Source = KRepoRoot / "re/solidworks/examples/.SLDPRT/example.SLDPRT"
    with LedgerType(StorePath, create=True):
        pass
    with RecoveryType(StorePath) as Recovery:
        Cold = CacheType(KRepoRoot, Recovery)
        First, Neutral = Cold.decode(
            Source.read_bytes(), "solidworks", Source.name, None, {"probe": "first"}
        )
        Warm = CacheType(KRepoRoot, Recovery)
        Second, Repeated = Warm.decode(
            Source.read_bytes(), "solidworks", Source.name, None, {"probe": "second"}
        )
        assert Neutral == Repeated and First["status"] == Second["status"]
        assert Warm.stats["public_decode_document"]["hits"] == 1
        assert Warm.stats["research_evidence"]["hits"] == 1
        Rejected = InspectCorrupt(Recovery, Warm, Source.read_bytes(), Source.name)
        assert Rejected
        print(
            EncodeJson(
                {
                    "cold": Cold.stats,
                    "warm": Warm.stats,
                    "status": Second["status"],
                    "corrupt_rejected": Rejected,
                }
            ),
            flush=True,
        )


# the integration runner keeps decoder execution behind a real Python process boundary
def test_cache_retains_unqualified_documents(tmp_path: FilePath) -> None:
    Result = RunProcess(
        [PythonBinary, "-B", str(FilePath(__file__)), str(tmp_path / "Store")],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode == 0, Result.stderr
    Receipt = DecodeJson(Result.stdout)
    assert Receipt["cold"]["public_decode_document"]["misses"] == 1
    assert Receipt["warm"]["public_decode_document"]["hits"] == 1


# the ordinary controller entry point owns initialization and exposes the cluster queue
def test_controller_exposes_failure_queue(tmp_path: FilePath) -> None:
    Command = [
        PythonBinary,
        "-B",
        str(KRepoRoot / "re/automation/Controller.py"),
        "--store",
        str(tmp_path / "Store"),
    ]
    Initialized = RunProcess(
        [*Command, "init"], capture_output=True, text=True, timeout=30, check=False
    )
    assert Initialized.returncode == 0, Initialized.stderr
    Status = RunProcess(
        [*Command, "failure-status"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert Status.returncode == 0, Status.stderr
    Receipt = DecodeJson(Status.stdout)
    assert Receipt["clusters"] == [] and Receipt["complete"] is False
    assert Receipt["repair_provider"] == "not_configured"


if __name__ == "__main__":
    RunCacheProbe(FilePath(Arguments[1]))
