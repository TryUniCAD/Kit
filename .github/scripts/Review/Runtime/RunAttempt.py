import subprocess as ProcessTools
from tempfile import TemporaryFile
from os import fdopen as OpenDescriptor, pipe as OpenPipe
from threading import Thread

from Runtime.Diagnostics.ReadEventsMut import ReadEventsMut

from Runtime.CheckFailureMut import CheckFailureMut
from Runtime.ReadSessionMut import ReadSessionMut


# one client invocation must preserve its exact session identity and isolate diagnostic streams
def RunAttempt(
    Current: list[str],
    Prompt: str,
    Timeout: float,
    Session: str | None,
    Counts: dict[str, int],
) -> str:
    ReadHandle, WriteHandle = OpenPipe()
    with (
        TemporaryFile() as ErrorFile,
        TemporaryFile() as EventsFile,
        OpenDescriptor(ReadHandle, "rb") as EventFile,
        OpenDescriptor(WriteHandle, "wb") as OutputFile,
    ):
        Reader = Thread(
            target=ReadEventsMut, args=(EventFile, Counts, EventsFile), daemon=True
        )
        Reader.start()
        try:
            Result = ProcessTools.run(
                Current,
                input=Prompt,
                text=True,
                check=False,
                timeout=Timeout,
                stdout=OutputFile,
                stderr=ErrorFile,
            )
        except ProcessTools.TimeoutExpired:
            ProcessTools.run(
                [
                    "docker",
                    "stop",
                    "--time=10",
                    Current[Current.index("--name") + 1],
                ],
                timeout=20,
                check=False,
                stdout=ProcessTools.DEVNULL,
                stderr=ProcessTools.DEVNULL,
            )
            raise TimeoutError(
                "Model exceeded its twenty minute execution safety limit"
            ) from None
        finally:
            OutputFile.close()
            Reader.join()
        if Result.returncode:
            CheckFailureMut(ErrorFile, Result.returncode)
        return ReadSessionMut(EventsFile, Session)
