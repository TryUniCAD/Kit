import os as OsTools
from pathlib import Path

# the checkout holding these scripts is trusted because the workflow selected and checked it out
KCheckout = Path(__file__).resolve().parents[3]

# runner file commands and event payloads live in the runner work folder temporary directory beside the checkout
KRunnerTemp = KCheckout.parent.parent / "_temp"


# environment supplied runner locations must agree with the trusted layout before scripts rely on them
def RunnerTemp() -> Path:
    Declared = OsTools.environ.get("RUNNER_TEMP")
    if Declared is not None and OsTools.path.realpath(Declared) != str(KRunnerTemp):
        raise ValueError(
            "Runner temporary directory disagrees with the checkout layout"
        )
    return KRunnerTemp


# untrusted locations are accepted only when they resolve inside the checkout or the trusted runner temporary directory
def TrustedPath(Value: str) -> Path:
    Resolved = OsTools.path.realpath(Value)
    for RootPath in (str(KCheckout), str(RunnerTemp())):
        if Resolved.startswith(OsTools.path.join(RootPath, "")):
            return Path(Resolved)
    raise ValueError("Runner path escapes the permitted job directories")
