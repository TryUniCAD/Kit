from pathlib import Path as FilePath

from tests.CliResearch.DirectReader import DirectReader
from tests.CliResearch.NativeVerification.ControlManifest import ControlManifest


# saved edit regressions must decode the committed native input in a separate candidate process
def SavedEditSource(TmpPath: FilePath, CaseName: str) -> FilePath:
    AssetPath = (
        "re/solidworks/measurements/2026/SavedEditRepair/Fixtures/"
        + CaseName
        + ".SLDPRT"
    )
    OutputPath = TmpPath / "Decoded"
    Result = DirectReader(
        TmpPath,
        "SolidworksReader.py",
        "--manifest",
        str(ControlManifest(TmpPath, AssetPath, "sldprt")),
        "--asset",
        AssetPath,
        "--output",
        str(OutputPath),
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    return OutputPath / "document.json"
