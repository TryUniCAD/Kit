from pathlib import Path as FilePath
from subprocess import run as RunProcess


# each identity component must independently invalidate a resident reader
def CauseDrift(Checkout: FilePath, Identity: str) -> None:
    if Identity == "head":
        _ = RunProcess(
            (
                "git",
                "-c",
                "user.name=Reader Session Test",
                "-c",
                "user.email=reader-test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "--allow-empty",
                "--no-verify",
                "-m",
                "Test reader identity drift",
            ),
            cwd=Checkout,
            capture_output=True,
            check=True,
            timeout=30,
        )
        return
    Changed = (
        Checkout
        / {
            "sdk": "src/convert/Commands/CliOptions.py",
            "data": "src/convert/adapters/solidworks/Config/RootLayout.json",
            "tool": "re/automation/SolidworksReadSession.py",
        }[Identity]
    )
    with Changed.open("ab") as Source:
        _ = Source.write(b"\n")
