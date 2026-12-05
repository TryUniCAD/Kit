from json import loads as ParseJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark as CaseMark

from tests.Research.Controller.PrepareDrift import PrepareDrift


# fresh control processes must drain the saved run after head advances while resume still rejects the changed source
@CaseMark.parametrize("Action", ("pause", "stop"))
def CheckDrift(TmpPath: FilePath, Action: str) -> None:
    Checkout, RunPath, PlanText = PrepareDrift(TmpPath)
    Automation = FilePath(__file__).resolve().parents[3] / "re/automation"
    Script = (
        "import json,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]);"
        "from EncoderRoundTrip.CatalogueProgramme import main;"
        "print(json.dumps(main(Path(sys.argv[2]),Path(sys.argv[3]),1,[],"
        "sys.argv[4]=='resume',sys.argv[4]=='pause',sys.argv[4]=='stop')))"
    )
    Command = [
        PythonExe,
        "-I",
        "-B",
        "-c",
        Script,
        str(Automation),
        str(Checkout),
        str(RunPath),
    ]
    Reply = RunProcess(
        [*Command, Action],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert Reply.returncode == 0, Reply.stderr
    assert ParseJson(Reply.stdout)["status"] == (
        "pausing" if Action == "pause" else "stopping"
    )
    Marker = (
        "ProgrammeCatalogueStop.json"
        if Action == "stop"
        else "ProgrammeCatalogueControl.json"
    )
    assert ParseJson((RunPath / Marker).read_bytes()) == {"action": Action}
    assert ParseJson((RunPath / "Catalogue/CataloguePause.json").read_bytes()) == {
        "paused": True
    }
    assert (RunPath / "ProgrammeCataloguePlan.json").read_text(
        encoding="utf-8"
    ) == PlanText
    Resume = RunProcess(
        [*Command, "resume"],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert Resume.returncode != 0
    assert "original pinned checkout" in Resume.stderr
    assert not list(RunPath.glob("CatalogueChunk*.log"))
