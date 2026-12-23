from pathlib import Path as FilePath
from sys import executable as PythonPath, platform as PlatformName


# the same installed command must reach both reader execution modes
def ReaderArgs(Checkout: FilePath, *Arguments: str) -> tuple[str, ...]:
    Launcher = FilePath(PythonPath).with_name(
        "kit.exe" if PlatformName == "win32" else "kit"
    )
    return (
        str(Launcher),
        "research",
        "--offline",
        "--root",
        str(Checkout),
        "solidworks",
        *Arguments,
    )
