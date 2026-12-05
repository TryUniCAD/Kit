# SPDX-License-Identifier: MIT
from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import Popen as StartProcess
from sys import executable as PythonBinary, platform as PlatformName
from time import monotonic as ReadClock, sleep as SleepBrief


# the fixed process driver exercises actual Windows mutex and filesystem boundaries without CAD
KProbePath = (
    FilePath(__file__).resolve().with_name("OracleAdmissionProbe.py")
)


# bounded marker polling observes the child processes without replacing their ownership logic
def AwaitMarker(Marker: FilePath) -> None:
    Deadline = ReadClock() + 15
    while not Marker.is_file():
        if ReadClock() >= Deadline:
            raise RuntimeError("oracle admission process did not publish its marker")
        SleepBrief(0.02)


# independent processes prove ownership without launching the native application
def CheckOracleWait(TmpPath, Scenario):
    Holder = StartProcess([PythonBinary, "-B", str(KProbePath), "hold"], cwd=TmpPath)
    Waiter = None
    try:
        AwaitMarker(TmpPath / "Held.json")
        ModeName = Scenario if Scenario not in {"host", "manifest"} else "alter"
        Waiter = StartProcess(
            [PythonBinary, "-B", str(KProbePath), ModeName], cwd=TmpPath
        )
        AwaitMarker(TmpPath / "Ready.json")
        AwaitMarker(TmpPath / "Prepared" / "OracleAdmission.json")
        assert not (TmpPath / "Admitted.json").exists()
        if Scenario == "cancel":
            (TmpPath / "CataloguePause.json").write_text("{}", encoding="utf-8")
        elif Scenario == "pool":
            (TmpPath / "State" / "pauses.json").write_text('{"pools":{"authoring-solidworks":"paused"}}', encoding="utf-8")
        elif Scenario in {"input", "job"}:
            Target = TmpPath / "State" / "sessions" / "Probe" / ("inputs/Case.json" if Scenario == "input" else "job.json")
            Target.write_text("{}", encoding="utf-8")
        elif Scenario == "alter":
            CasePath = next((TmpPath / "Prepared").glob("Case*/ConfiguredCase.json"))
            CasePath.write_text("{}", encoding="utf-8")
        elif Scenario == "host":
            (TmpPath / "Host.json").write_text("{}", encoding="utf-8")
        elif Scenario == "manifest":
            (TmpPath / "Prepared" / "BatchManifest.json").write_text(
                "{}", encoding="utf-8"
            )
        if Scenario in {"wait", "alter", "manifest"}:
            (TmpPath / "Release.json").write_text("{}", encoding="utf-8")
        assert Waiter.wait(timeout=20) == 0
        Outcome = DecodeJson((TmpPath / "Finished.json").read_bytes())
        assert Outcome["admitted"] is (Scenario == "wait")
        if Scenario in {"cancel", "pool"}:
            assert "paused" in Outcome["reason"] and Outcome["seconds"] < 3
            assert Holder.poll() is None
        if Scenario == "expire":
            assert "expired" in Outcome["reason"] and Outcome["seconds"] < 4
        if Scenario == "deadline":
            assert "stop deadline" in Outcome["reason"] and Outcome["seconds"] < 4
        if Scenario in {"alter", "manifest", "host", "input", "job"}:
            assert "changed" in Outcome["reason"]
        if Scenario == "legacy":
            assert "existing SOLIDWORKS owner" in Outcome["reason"]
        if Scenario != "wait":
            Schedule = DecodeJson((TmpPath / "Prepared" / "DesktopSchedule.json").read_bytes())
            assert Schedule["status"] == "failed" and Schedule["groups"] == []
            assert not list((TmpPath / "Prepared").glob("Group*"))
        Admission = DecodeJson(
            (TmpPath / "Prepared" / "OracleAdmission.json").read_bytes()
        )
        assert Admission["requested_wait_seconds"] == (
            0 if Scenario == "legacy" else 1 if Scenario == "expire" else 15
        )
    finally:
        (TmpPath / "Release.json").write_text("{}", encoding="utf-8")
        for Child in (Waiter, Holder):
            if Child is not None:
                try:
                    Child.wait(timeout=10)
                finally:
                    if Child.poll() is None:
                        Child.kill()
                        Child.wait(timeout=5)


if __name__ == "__main__":
    from sys import argv
    CheckOracleWait(FilePath.cwd(), argv[1])
