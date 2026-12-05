from hashlib import sha256 as HashBytes
from json import dumps as DumpJson, loads as LoadJson
from os import environ as ProcessEnvironment, pathsep as PathSeparator
from pathlib import Path as FilePath
from shutil import copyfile as CopyFile
from subprocess import CompletedProcess, run as RunProcess
from sys import executable as PythonExe, platform as Platform

from pytest import mark as TestMark

from tests.CliResearch.ResearchRoot import ResearchRoot
from tests.Research.Inference.Authoring.Pipeline.RunPipeline import RunPipeline


# the candidate must stay inside the research path and be compared against sealed sources
@TestMark.skipif(Platform == "win32", reason="uses a posix executable protocol peer")
def CheckGroup(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    Catalogue = TmpPath / "Capture" / "CatalogueResult.json"
    Setup = LoadJson(
        RunPipeline(
            RootPath / "re/solidworks/CatalogueEvidence/OfflineReplayFixture.py",
            Catalogue.parent,
            "fresh_process",
            "--grouped",
        )
    )
    Originals = Catalogue.read_bytes()
    Trace = TmpPath / "Calls.log"
    Image = ProcessEnvironment.get("KIT_GAP_REPAIR_TEST_IMAGE")
    EnvValue = RepairEnv(TmpPath, UseDocker=Image is not None)
    Profile = TmpPath / "Profile.json"
    _ = Profile.write_text(
        DumpJson(
            {
                "image": Image or "sha256:" + "a" * 64,
                "modules": [
                    "src/convert/adapters/solidworks/Core/Extrusion/ReadEndMode.py"
                ],
                "guidance": "Investigate the unresolved rule from the grouped evidence.",
                "max_calls": 1,
            }
        ),
        encoding="utf-8",
    )
    Output = TmpPath / "Repair"
    Result = RunRepair(TmpPath, RootPath, Catalogue, Output, Profile, EnvValue)
    assert Result.returncode in (0, 2), Result.stdout + Result.stderr
    Receipts = list(Output.rglob("Offline-*.json"))
    assert len(Receipts) == 1
    Offline = LoadJson(Receipts[0].read_bytes())
    assert Offline["status"] == "refuted"
    assert {Entry["source_sha256"] for Entry in Offline["archives"]} == {
        Entry["member"]["sha256"] for Entry in Setup
    }
    assert all(Entry["target_before"] > 0 for Entry in Offline["archives"])
    assert all(Entry["target_after"] > 0 for Entry in Offline["archives"])
    assert Offline["portable_complete"] is False
    assert Offline["native_acceptance"] == "not_established"
    CheckSources(Catalogue, Originals, [FilePath(Entry["bundle"]) for Entry in Setup])
    Calls = Trace.read_text(encoding="utf-8").splitlines()
    assert Calls[0] == "codex" and Calls.count("codex") == 1
    if Image is None:
        assert Calls == ["codex", "saved-file-probe", "saved-file-probe"]


# offline qualification must leave both the programme report and stored captures intact
def CheckSources(
    Catalogue: FilePath, Originals: bytes, Bundles: list[FilePath]
) -> None:
    assert Catalogue.read_bytes() == Originals
    for Bundle in Bundles:
        assert HashBytes(Bundle.read_bytes()).hexdigest() == Bundle.name


# the cli must preserve its normal downstream dispatch and require a pinned saved report
def RunRepair(
    WorkPath: FilePath,
    RootPath: FilePath,
    Catalogue: FilePath,
    Output: FilePath,
    Profile: FilePath,
    EnvValue: dict[str, str],
) -> CompletedProcess[str]:
    return RunProcess(
        [
            str(FilePath(PythonExe).with_name("kit")),
            "run",
            "--root",
            str(RootPath),
            "solidworks",
            "--repair-saved",
            str(Catalogue),
            "--codex-repair",
            str(Profile),
            "--directory",
            str(Output),
        ],
        cwd=WorkPath,
        env=EnvValue,
        check=False,
        capture_output=True,
        encoding="utf-8",
        timeout=300,
    )


# the provider is deterministic and the optional real container uses the same pinned fixture
def RepairEnv(TmpPath: FilePath, *, UseDocker: bool) -> dict[str, str]:
    BinPath = TmpPath / "Bin"
    BinPath.mkdir()
    Source = FilePath(__file__).with_name("RepairPeer.py").read_text(encoding="utf-8")
    for PeerName in ("codex",) if UseDocker else ("codex", "docker"):
        PeerPath = BinPath / PeerName
        _ = PeerPath.write_text(f"#!{PythonExe}\n" + Source, encoding="utf-8")
        PeerPath.chmod(0o700)
    return {
        **ProcessEnvironment,
        "PATH": str(BinPath) + PathSeparator + ProcessEnvironment.get("PATH", ""),
    }


# an interrupted repair must keep the programme parked even when more native captures are queued
@TestMark.skipif(Platform == "win32", reason="uses a posix executable protocol peer")
def CheckResume(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    Capture = TmpPath / "Capture"
    _ = RunPipeline(
        RootPath / "re/solidworks/CatalogueEvidence/OfflineReplayFixture.py",
        Capture,
        "fresh_process",
        "--grouped",
    )
    Checkout = BuildCheckout(TmpPath)
    Trace = TmpPath / "Calls.log"
    EnvValue = {
        **RepairEnv(TmpPath, UseDocker=False),
        "KIT_GAP_REPAIR_FAIL_PROVIDER": "1",
    }
    RunPath = TmpPath / "Programme"
    for RunMode in ("start", "resume"):
        Reply = RunProcess(
            [
                PythonExe,
                "-B",
                str(FilePath(__file__).with_name("RepairProgrammePeer.py")),
                str(RootPath / "re/automation"),
                str(Checkout),
                str(RunPath),
                RunMode,
            ],
            env=EnvValue,
            check=False,
            capture_output=True,
            encoding="utf-8",
            timeout=300,
        )
        assert Reply.returncode == 0, Reply.stdout + Reply.stderr
        assert LoadJson(Reply.stdout)["status"] == "blocked"
        assert (RunPath / "CatalogueChunk000001Receipt.json").is_file()
        assert not (RunPath / "CatalogueChunk000002.log").exists()
    assert Trace.read_text(encoding="utf-8").splitlines() == [
        "catalogue-child",
        "codex",
    ]
    assert (RunPath / "CodexRepair" / "Result.json").is_file()


# a separate pinned checkout lets the real scheduler control a deterministic child process
def BuildCheckout(TmpPath: FilePath) -> FilePath:
    Checkout = TmpPath / "Checkout"
    Child = Checkout / "re/automation/InferenceGrid/RunFeatureCatalogue.py"
    Child.parent.mkdir(parents=True)
    _ = CopyFile(FilePath(__file__).with_name("RepairCataloguePeer.py"), Child)
    Module = Checkout / "src/convert/adapters/solidworks/Core/Extrusion/ReadEndMode.py"
    Module.parent.mkdir(parents=True)
    _ = Module.write_text("MODE = 1\n", encoding="utf-8")
    Commands = (
        ("init", "-q"),
        ("add", "."),
        (
            "-c",
            "user.name=Catalogue process fixture",
            "-c",
            "user.email=catalogue@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "Pin catalogue fixture",
        ),
    )
    for Command in Commands:
        _ = RunProcess(["git", "-C", str(Checkout), *Command], check=True, timeout=30)
    return Checkout
