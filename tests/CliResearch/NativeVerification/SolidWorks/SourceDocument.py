from pathlib import Path as FilePath

from tests.CliResearch.DirectReader import DirectReader
from tests.CliResearch.EncoderRoundTrip.ExactReceiptTests import BuildColdSource
from tests.CliResearch.EncoderRoundTrip.RunEncoder import RunEncoder
from tests.CliResearch.NativeVerification.ControlManifest import ControlManifest
from tests.CliResearch.ResearchRoot import ResearchRoot


# native regression observations must compare with real decoder output from the candidate checkout
def SourceDocument(TmpPath: FilePath, SourceName: str) -> FilePath:
    OutputPath = TmpPath / "Decoded"
    if SourceName == "Polygon":
        RootPath = ResearchRoot()
        InputsPath = RootPath / "re/solidworks/measurements/2026/EncoderRoundTrip"
        SourcePath = BuildColdSource(TmpPath, RootPath, InputsPath)
        Result = RunEncoder(TmpPath, "solidworks", SourcePath, OutputPath, "12.19")
    else:
        AssetPath = (
            "re/solidworks/measurements/2026/AutomationSemantics/"
            + SourceName
            + ".SLDPRT"
            if SourceName.startswith("Saved")
            else "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT"
        )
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
