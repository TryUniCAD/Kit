from json import dumps as EncodeJson, loads as ParseJson
from os import environ as KEnvironment
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark as TestMark

from tests.Research.Controller.CatalogueExhaustedTests import PrepareFixture


# startup defaults must reach a revision pinned child without modifying operator configuration or starting native applications
@TestMark.parametrize("SelectMode", ("desktop", "explicit", "offline", "missing"))
def CheckNativeStart(TmpPath: FilePath, SelectMode: str) -> None:
    Checkout = PrepareFixture(TmpPath)
    RunPath = TmpPath / "Run"
    HostPath = TmpPath / ".kit/desktop/SolidWorksHost.json"
    HostPath.parent.mkdir(parents=True)
    Installed = TmpPath / "Installed"
    _ = Installed.write_bytes(b"fixture path only")
    HostBytes = EncodeJson(
        {
            "executable": str(Installed),
            "interop_assembly": str(Installed),
            "verification_mode": "document_reopen",
        }
    ).encode()
    if SelectMode != "missing":
        _ = HostPath.write_bytes(HostBytes)
    Arguments = ["--catalogue", "fixture", "--workers=3"]
    if SelectMode == "explicit":
        Arguments.extend(("--solidworks-host", str(HostPath), "--capture-mode=holdout"))
    Automation = FilePath(__file__).resolve().parents[3] / "re/automation"
    Script = (
        "import json,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]);"
        + "from EncoderRoundTrip.CatalogueProgramme import main;"
        + "print(json.dumps(main(Path(sys.argv[2]),Path(sys.argv[3]),3600,"
        + "json.loads(sys.argv[4]),False,False,False,native_defaults=sys.argv[5]=='yes')))"
    )
    Reply = RunProcess(
        [
            PythonExe,
            "-B",
            "-c",
            Script,
            str(Automation),
            str(Checkout),
            str(RunPath),
            EncodeJson(Arguments),
            "no" if SelectMode == "offline" else "yes",
        ],
        env={**KEnvironment, "HOME": str(TmpPath), "USERPROFILE": str(TmpPath)},
        capture_output=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    if SelectMode == "missing":
        assert Reply.returncode != 0 and "native programme requires" in Reply.stderr
        assert not (RunPath / "CatalogueChunk000001.log").exists()
        return
    assert Reply.returncode == 0, Reply.stderr
    assert ParseJson(Reply.stdout)["status"] == "blocked"
    Plan = ParseJson((RunPath / "ProgrammeCataloguePlan.json").read_bytes())
    Forwarded = Plan["arguments"]
    assert "--workers=3" in Forwarded and "--workers" not in Forwarded
    assert HostPath.read_bytes() == HostBytes
    PrivateHost = RunPath / "ProgrammeSolidWorksHost.json"
    if SelectMode == "offline":
        assert Forwarded == Arguments and not PrivateHost.exists()
        return
    assert "--author-samples" in Forwarded and "--native-ready" in Forwarded
    assert Forwarded[Forwarded.index("--authoring-grid") + 1] == "three-values"
    if SelectMode == "explicit":
        assert Forwarded[Forwarded.index("--solidworks-host") + 1] == str(HostPath)
        assert (
            "--capture-mode=holdout" in Forwarded and "--capture-mode" not in Forwarded
        )
        assert not PrivateHost.exists()
    else:
        assert (
            ParseJson(PrivateHost.read_bytes())["verification_mode"] == "fresh_process"
        )
        assert Forwarded[Forwarded.index("--solidworks-host") + 1] == str(PrivateHost)
