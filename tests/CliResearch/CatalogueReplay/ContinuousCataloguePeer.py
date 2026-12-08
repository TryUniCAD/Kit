from argparse import ArgumentParser
from json import dumps as DumpJson, loads as LoadJson
from os import environ as ProcessEnvironment
from pathlib import Path as FilePath
from shutil import copytree as CopyTree
from time import monotonic as ClockTime, sleep as SleepFor


# native progress must remain independent while a provider process waits for new capture evidence
def PublishReport() -> None:
    Parser = ArgumentParser()
    _ = Parser.add_argument("--directory", required=True, type=FilePath)
    Options, _ = Parser.parse_known_args()
    FixturePath = FilePath(__file__).resolve().parents[4]
    Catalogue = Options.directory
    ResultPath = Catalogue / "CatalogueResult.json"
    IsResume = ResultPath.exists()
    with (FixturePath / "Calls.log").open("a", encoding="utf-8") as Trace:
        _ = Trace.write("catalogue-child\n")
    if not IsResume:
        _ = CopyTree(FixturePath / "Capture", Catalogue)
        _ = (Catalogue / "AuthoringRun.json").write_text("{}", encoding="utf-8")
    else:
        WaitForModel(FixturePath)
        if (
            ProcessEnvironment.get("KIT_CAPTURE_PRIORITY_PAUSE")
            and not (FixturePath / "NativeSecond.json").exists()
        ):
            _ = (FixturePath / "Programme/ProgrammeCatalogueControl.json").write_text(
                DumpJson({"action": "pause"}), encoding="utf-8"
            )
        _ = (FixturePath / "NativeSecond.json").write_text("{}", encoding="utf-8")
    Report = LoadJson(ResultPath.read_bytes())
    Report["samples"]["pending"] = {
        "status": "queued" if not IsResume else "rejected",
        "native_verified": False,
        "jobs": [{"id": "future", "state": "queued" if not IsResume else "rejected"}],
    }
    _ = ResultPath.write_text(DumpJson(Report), encoding="utf-8")
    print(DumpJson({**Report, "result": str(ResultPath)}))


# the independent native process must observe a real provider invocation before releasing its control signal
def WaitForModel(FixturePath: FilePath) -> None:
    Deadline = ClockTime() + 60
    while (
        "codex"
        not in (FixturePath / "Calls.log").read_text(encoding="utf-8").splitlines()
    ):
        if ClockTime() >= Deadline:
            raise RuntimeError("provider never overlapped the native child")
        SleepFor(0.02)


if __name__ == "__main__":
    PublishReport()
    raise SystemExit(2)
