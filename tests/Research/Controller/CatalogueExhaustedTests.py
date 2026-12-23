from json import loads as ParseJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.Controller.PrepareFixture import PrepareFixture


# settled unresolved observations must publish the first report without reopening an idle native catalogue
def CheckExhausted(TmpPath: FilePath) -> None:
    Checkout = PrepareFixture(TmpPath)
    RunPath = TmpPath / "Run"
    Automation = FilePath(__file__).resolve().parents[3] / "re/automation"
    Script = (
        "import json,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]);"
        + "from EncoderRoundTrip.CatalogueProgramme import main;"
        + "print(json.dumps(main(Path(sys.argv[2]),Path(sys.argv[3]),3600,"
        + "['--catalogue','fixture'],False,False,False)))"
    )
    Reply = RunProcess(
        [PythonExe, "-B", "-c", Script, str(Automation), str(Checkout), str(RunPath)],
        capture_output=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert Reply.returncode == 0, Reply.stderr
    Result = ParseJson(Reply.stdout)
    assert Result["status"] == "blocked" and Result["chunk"] == 1
    assert (
        Result["blocked_reason"]
        == "authoring jobs are settled with unresolved coverage"
    )
    assert (RunPath / "CatalogueChunk000001Receipt.json").is_file()
    assert not (RunPath / "CatalogueChunk000002.log").exists()
