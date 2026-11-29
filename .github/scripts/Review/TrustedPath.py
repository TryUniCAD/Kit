import os as OsTools
from pathlib import Path
from tempfile import gettempdir


# runner supplied locations are untrusted until they resolve inside the job temporary root or system temporary root or checkout
def TrustedPath(Value: str) -> Path:
    Resolved = OsTools.path.realpath(Value)
    for RootPath in (
        OsTools.environ.get("RUNNER_TEMP", ""),
        gettempdir(),
        OsTools.getcwd(),
    ):
        Prefix = OsTools.path.join(OsTools.path.realpath(RootPath), "")
        if RootPath and Resolved.startswith(Prefix):
            return Path(Resolved)
    raise ValueError("Runner path escapes the permitted job directories")
