from collections.abc import Mapping
from json import loads as DecodeJson
from pathlib import Path as FilePath
from time import monotonic as ClockTime, sleep as WaitSeconds
from typing import cast as CastType


# a missing startup frame must fail cleanly instead of hanging the test runner
def ReadFrame(Output: FilePath) -> Mapping[str, object]:
    Deadline = ClockTime() + 90
    while ClockTime() < Deadline:
        with Output.open(encoding="utf-8") as Source:
            FrameText = Source.readline()
        if FrameText.endswith("\n"):
            Frame = DecodeJson(FrameText)
            assert isinstance(Frame, dict), FrameText
            return CastType(Mapping[str, object], Frame)
        WaitSeconds(0.05)
    raise TimeoutError("resident reader did not emit its ready frame")
