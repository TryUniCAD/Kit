# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from hashlib import sha256 as HashBytes
from importlib import import_module as ImportModule
from json import dumps as EncodeJson, loads as DecodeJson
from os import environ as ProcessEnv
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import argv as Arguments, executable as PythonBinary
from tempfile import TemporaryDirectory

from pytest import mark as MarkTests, raises as ExpectError

# the test subprocess resolves the checkout under verification even inside a shard
KRepoRoot = FilePath(__file__).resolve().parents[4]


# group manifests exercise the actual case ownership and pinning boundary
def MakeGroup(RootPath: FilePath, Recipe: str) -> tuple[FilePath, list[dict[str, str]]]:
    Output = RootPath / Recipe
    Output.mkdir()
    Configuration = Output / "ConfiguredCase.json"
    _ = Configuration.write_text(EncodeJson({"recipe": Recipe}), encoding="utf-8")
    Manifest = RootPath / f"{Recipe}.json"
    CaseRows = [{"output": str(Output), "configuration": str(Configuration)}]
    _ = Manifest.write_text(
        EncodeJson({"schema": 1, "cases": CaseRows}), encoding="utf-8"
    )
    return Manifest, CaseRows


# counters stand in for admission planning while the phase peer exercises disk recovery
def RetainedCount(CaseRows: list[dict[str, str]], PhaseName: str) -> int:
    return 1 + len(CaseRows) * (1 if PhaseName == "first" else 6)


# byte comparisons distinguish kept author evidence from deliberate recapture
def InspectRetry(
    RootPath: FilePath, Recipe: str, PhaseNames: list[str], ArchiveName: str
) -> None:
    BaselineName = f"{Recipe}-solidworks-baseline-a.SLDPRT"
    Baseline = RootPath / Recipe / Recipe / BaselineName
    LastAuthor = len(PhaseNames) - 1 - PhaseNames[::-1].index("first")
    assert Baseline.read_text(encoding="ascii") == f"{Recipe}-{LastAuthor}"
    Summary = DecodeJson((RootPath / f"{Recipe}.Recovery.json").read_bytes())
    assert (
        Summary["baseline_sha256"][str(Baseline)]
        == HashBytes(Baseline.read_bytes()).hexdigest()
    )
    assert Summary["attempts"] == {
        NameValue: PhaseNames.count(NameValue) for NameValue in ("first", "second")
    }
    Archive = RootPath / ArchiveName
    Manifest = DecodeJson((Archive / "Recovery.json").read_bytes())
    for Failure in Manifest["failures"]:
        Lifetime = FilePath(Failure["folder"]) / "Lifetime.json"
        assert (
            Failure["lifetime_sha256"] == HashBytes(Lifetime.read_bytes()).hexdigest()
        )


# failed second phase outputs must never reach the replacement verifier as existing files
def InspectArchive(RootPath: FilePath, Recipe: str) -> str:
    (Archive,) = RootPath.glob("f-*")
    if Recipe == "Changed":
        Baseline = Archive / "0" / Recipe / f"{Recipe}-solidworks-baseline-a.SLDPRT"
        assert Baseline.read_text(encoding="ascii") == "damaged source"
    if Recipe in {"Changed", "Unchanged"}:
        for NameValue in (
            f"{Recipe}-solidworks-baseline-b.SLDPRT",
            f"{Recipe}-solidworks-edit-depth-2.SLDPRT",
            f"{Recipe}-solidworks-units-inch.SLDPRT",
            "second-timings.json",
            "measurements.json",
            "receipt.json",
        ):
            (Saved,) = Archive.rglob(NameValue)
            assert Saved.read_text(encoding="ascii") == f"{Recipe}-1"
    return Archive.name


# an independent successful group must keep its work when another group crashes
def RunRecovery(RootPath: FilePath, Recipe: str) -> None:
    Peers = ImportModule("CatalogueCrashSession")
    Recovery = ImportModule("CaptureTools.Catalogue.SolidWorks.DesktopRecovery")
    Session = Peers.CrashSession(RootPath, ("success", "success"))
    Recovery.RunDesktopGroup(
        Session.AsSession(), MakeGroup(RootPath, "Healthy"), RetainedCount
    )
    Artifacts = {
        Child: Child.read_bytes()
        for Child in (RootPath / "Healthy").rglob("*")
        if Child.is_file()
    }
    Group = MakeGroup(RootPath, Recipe)
    Outcomes, Expected = {
        "AuthorCrash": (("crash", "success", "success"), ["first", "first", "second"]),
        "Registration": (
            ("registration", "success", "success"),
            ["first", "first", "second"],
        ),
        "Unchanged": (("success", "crash", "success"), ["first", "second", "second"]),
        "Changed": (
            ("success", "changed", "success", "success"),
            ["first", "second", "first", "second"],
        ),
        "Exhaustion": (("crash", "crash", "crash"), ["first", "first", "first"]),
        "Unconfirmed": (("unconfirmed",), ["first"]),
        "Validation": (("validation",), ["first"]),
    }[Recipe]
    Session = Peers.CrashSession(RootPath, Outcomes)
    if Recipe in {"Exhaustion", "Unconfirmed", "Validation"}:
        InspectRefusal(Session.AsSession(), Group, Recipe)
    else:
        Recovery.RunDesktopGroup(Session.AsSession(), Group, RetainedCount)
        InspectRetry(RootPath, Recipe, Expected, InspectArchive(RootPath, Recipe))
    assert Session.Phases == Expected
    assert all(Child.read_bytes() == Content for Child, Content in Artifacts.items())


# recovery limits and uncertain process ownership must fail before another launch
def InspectRefusal(Session: object, Group: object, Recipe: str) -> None:
    Recovery = ImportModule("CaptureTools.Catalogue.SolidWorks.DesktopRecovery")
    Error: type[Exception] = Recovery.DesktopGroupFailure
    if Recipe == "Unconfirmed":
        Error = ValueError
    elif Recipe == "Validation":
        Error = RuntimeError
    Message = (
        "confirmed owned process exit"
        if Recipe == "Unconfirmed"
        else (
            "nonretryable owned worker failure"
            if Recipe == "Validation"
            else "exhausted three owned attempts"
        )
    )
    with ExpectError(Error, match=Message):
        Recovery.RunDesktopGroup(Session, Group, RetainedCount)


# subprocess isolation exercises the same imports as an operated catalogue checkout
@MarkTests.parametrize(
    "Recipe",
    (
        "AuthorCrash",
        "Unchanged",
        "Changed",
        "Exhaustion",
        "Unconfirmed",
        "Registration",
        "Validation",
    ),
)
def TestRetryGroup(Recipe: str) -> None:
    Process = RunProcess(
        [PythonBinary, "-B", str(FilePath(__file__).resolve()), Recipe],
        cwd=KRepoRoot,
        env={**ProcessEnv, "PYTHONPATH": str(KRepoRoot / "re/automation")},
        capture_output=True,
        text=True,
        check=False,
        timeout=40,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr


if __name__ == "__main__":

    # fixed scenario names prevent process arguments from choosing filesystem paths
    KSelected = {
        NameValue: NameValue
        for NameValue in (
            "AuthorCrash",
            "Unchanged",
            "Changed",
            "Exhaustion",
            "Unconfirmed",
            "Registration",
            "Validation",
        )
    }[Arguments[1]]
    with TemporaryDirectory(prefix="CatalogueRecovery") as Temporary:
        RunRecovery(FilePath(Temporary), KSelected)
