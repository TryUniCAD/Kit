from json import loads as DecodeJson
from pathlib import Path as FilePath

from tests.CliResearch.DirectReader import DirectReader


# translated edge names must preserve the measured order of the backed sketch points
def CheckLocaleEdge(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "CUBIERTA DE TURBINA 1.SLDPRT"
    )
    Target = TmpPath / "LocalizedEdge"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    Entity = next(
        Entity
        for Sketch in Document["sketches"]["$tuple"]
        for Entity in Sketch["entities"]["$tuple"]
        if Entity["id"] == "sldprt:sketch:645:native:346293"
    )
    assert Entity["attributes"]["projected_handles"]["$tuple"] == [4, 6]
    Geometry = Entity["geometry"]
    assert Geometry["$type"] == "LineGeometry"
    assert (Geometry["start"]["x"], Geometry["start"]["y"]) == (-81.732457380145, -1.17)
    assert (Geometry["end"]["x"], Geometry["end"]["y"]) == (-81.732457380145, 52.53)
