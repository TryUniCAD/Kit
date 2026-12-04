from os import environ as KEnvironment
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath

from pytest import mark as TestMark


# explicit checkout startup must refuse missing native configuration without reading malformed global presets or launching cad
@TestMark.parametrize("RootEquals", (False, True))
def CheckMissingHost(TmpPath: FilePath, RootEquals: bool) -> None:
    Checkout = FilePath(__file__).resolve().parents[3]
    ConfigPath = TmpPath / "RunDefaults.json"
    _ = ConfigPath.write_text("{", encoding="utf-8")
    RootArgs = ("--root=" + str(Checkout),) if RootEquals else ("--root", str(Checkout))
    Reply = RunProcess(
        (
            KPythonPath,
            "-I",
            "-m",
            "KitCli",
            "run",
            *RootArgs,
            "solidworks",
            "--directory",
            str(TmpPath / "Run"),
        ),
        env={
            **KEnvironment,
            "KIT_RUN_DEFAULTS": str(ConfigPath),
            "HOME": str(TmpPath),
            "USERPROFILE": str(TmpPath),
        },
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Reply.returncode == 1, Reply.stderr
    assert "native programme requires" in Reply.stderr
    assert "JSONDecodeError" not in Reply.stderr
    assert not (TmpPath / "Run/CatalogueChunk000001.log").exists()
