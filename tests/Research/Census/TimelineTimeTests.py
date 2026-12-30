from json import loads as ParseJson
from pathlib import Path as FilePath
import subprocess as Subprocess
import sys as System


# pinned discovery archives exercise both word orders against a separate embedded save clock
def CheckWireTimes() -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Program = RootPath / "re/solidworks/records/DefaultTimeline2026/VerifyTimes.py"
    Result = Subprocess.run(
        [System.executable, "-B", str(Program)],
        cwd=RootPath,
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode == 0, Result.stderr
    Report = ParseJson(Result.stdout)
    assert Report["capture_revision"] == "466dcb172dfa3803463e07ccde963ba01671d200"
    assert Report["clock"] == "docProps/core.xml modified_utc"
    assert Report["archives"] == Report["comments"] == 25
    assert Report["p03_comments_utc"] == "2026-11-14T20:30:04.861910+00:00"
    assert Report["groups"] == 18
    assert Report["skipped_names"] == 48
    assert Report["matched"] == 377
    assert Report["archive_lag_us"] == [-781447, 130849624]
    assert Report["archive_in_window"] == 202
    assert Report["windows_in_window"] == 0
    assert Report["windows_overflow"] == 308
    assert (
        Report["observations_sha256"]
        == "f060f1076fbf41343898d7e4d2d2e56ec7bb9db1e9028674509d73e6c490dd13"
    )
