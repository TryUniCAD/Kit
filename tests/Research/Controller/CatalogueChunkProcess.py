from json import dumps as EncodeJson, loads as ParseJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import MonkeyPatch as PatchScope

from tests.Research.ControllerPoolTests import ClaimName
from tests.Research.JobClient import JobClient


# the programme selection must cross the same store boundary as the controller processes that claim its work
def SelectChunk(
    Client: JobClient, GatePath: FilePath, MonkeyPatch: PatchScope, Cases: list[str]
) -> None:
    SubmissionList = [
        {"samples": ["case-a"], "capture": ["capture-ab"], "decode": "decode-a"},
        {"samples": ["case-b"], "capture": ["capture-ab"], "decode": "decode-b"},
        {"samples": ["case-c"], "capture": ["capture-c"], "decode": "decode-c"},
    ]
    StorePath = FilePath(Client.Command[-1])
    _ = GatePath.write_text(
        EncodeJson({"store": str(StorePath), "case_limit": 2}), encoding="utf-8"
    )
    MonkeyPatch.setenv("KIT_SOLIDWORKS_CATALOGUE_CHUNK", str(GatePath))
    Script = (
        "import json,sys; sys.path.insert(0,sys.argv[1]);"
        + "from SolidworksCatalogueChunk import prepare_gate;"
        + "prepare_gate(sys.argv[2],json.loads(sys.argv[3]))"
    )
    ArgumentList = [
        PythonExe,
        "-B",
        "-c",
        Script,
        str(FilePath(Client.Command[1]).parent),
        str(StorePath),
        EncodeJson(SubmissionList),
    ]
    Process = RunProcess(
        ArgumentList, capture_output=True, encoding="utf-8", timeout=60, check=False
    )
    assert Process.returncode == 0, Process.stderr
    assert ParseJson(GatePath.read_text(encoding="utf-8"))["cases"] == Cases


# ordinary lease settlement must unlock dependent work without bypassing controller receipt creation
def CompleteClaim(
    Client: JobClient, RunPath: FilePath, PoolName: str, JobName: str
) -> None:
    ClaimPath = RunPath / f"{JobName}Claim.json"
    ResultPath = RunPath / f"{JobName}Result.json"
    assert ClaimName(Client, ClaimPath, "--pool", PoolName) == JobName
    _ = ResultPath.write_text(EncodeJson({"job": JobName}), encoding="utf-8")
    _ = Client.RunCli(
        "finish",
        "--lease",
        str(ClaimPath),
        "--result",
        str(ResultPath),
        "--outcome",
        "completed",
        "--reason",
        "fixture complete",
    )
