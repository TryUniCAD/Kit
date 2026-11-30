import os as OsTools
import subprocess as ProcessTools
import time as TimeTools
from tempfile import TemporaryFile

from Runtime.CheckFailureMut import CheckFailureMut
from Runtime.PriceUsage import PriceUsage
from Runtime.ReadSessionMut import ReadSessionMut
from Runtime.ReadTrace import ReadTrace
from Runtime.RecordUsage import RecordUsage
from Runtime.StopModel import StopModel


# live provider counters must stop expensive work while preserving safe usage and the exact review session
def RunAttempt(
    Current: list[str], Prompt: str, Timeout: float, Session: str | None
) -> str:
    BudgetNano = int(OsTools.environ.get("REVIEW_BUDGET_CENTS", "25")) * 10000000
    if not 10000000 <= BudgetNano <= 100000000000:
        raise ValueError("Invalid live spending budget")
    with (
        TemporaryFile() as ErrorFile,
        TemporaryFile() as EventsFile,
        TemporaryFile(mode="w+t") as PromptFile,
    ):
        PromptFile.write(Prompt)
        PromptFile.seek(0)
        Started = TimeTools.monotonic()
        Outcome = "failed"
        try:
            with ProcessTools.Popen(
                Current,
                stdin=PromptFile,
                stdout=EventsFile,
                stderr=ErrorFile,
                text=True,
            ) as ChildProcess:
                try:
                    while ChildProcess.poll() is None:
                        Usage = ReadTrace()
                        if (
                            Usage is not None
                            and PriceUsage(
                                Usage["input_tokens"],
                                Usage["cached_input_tokens"],
                                Usage["output_tokens"],
                            )
                            >= BudgetNano
                        ):
                            Outcome = "budget_exhausted"
                            StopModel(Current, ChildProcess)
                            raise RuntimeError(
                                "Review paused at its API-equivalent spending limit"
                            )
                        if TimeTools.monotonic() - Started >= Timeout:
                            Outcome = "timeout"
                            StopModel(Current, ChildProcess)
                            raise TimeoutError(
                                "Model exceeded its execution safety limit"
                            )
                        try:
                            ChildProcess.wait(timeout=0.1)
                        except ProcessTools.TimeoutExpired:
                            continue
                except BaseException:
                    if ChildProcess.poll() is None:
                        StopModel(Current, ChildProcess)
                    raise
                ReturnCode = ChildProcess.returncode
            Outcome = "success" if ReturnCode == 0 else "failed"
            if ReturnCode:
                ErrorFile.seek(0)
                ErrorText = ErrorFile.read().lower()
                if b"session budget" in ErrorText or b"budget exceeded" in ErrorText:
                    Outcome = "budget_exhausted"
        finally:
            RecordUsage(
                EventsFile, TimeTools.monotonic() - Started, Outcome, ReadTrace()
            )
        if ReturnCode:
            CheckFailureMut(ErrorFile, ReturnCode)
        return ReadSessionMut(EventsFile, Session)
