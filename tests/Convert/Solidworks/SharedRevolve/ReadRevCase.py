from json import loads as LoadJson
from pathlib import PureWindowsPath

from convert.adapters.base.WriteOptions import WriteOptions
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot

# only the disclosed principal requests supply neutral documents for the historical measurements
KRevolveInputs = KMeasureRoot / "re/solidworks/v2026/corpus/revolve/MeasuredPrincipal01"

# the candidate bytes and the decoded streams have independent evidence in the two reports
KRevolveProof = KMeasureRoot / "re/solidworks/measurements/2026"

# the same archive identity must link each authored design to its inspection job and both receipts
KRevolvePins = {
    "Right": "dfbefdfc55e8b2354f277a2bfa0192874fb40792f75124596250c11bc26812a7",
    "Top": "08c42819d33e9796c3090e06daa82025a483796161e37546911d78e715d4f864",
}


# the inspection job supplies the measured self locator because the original requests also carry an alternate destination
def ReadRevCase(
    Plane: str, Quick: bool = False
) -> tuple[CadDocument, int, WriteOptions]:
    Request = LoadJson((KRevolveInputs / f"{Plane}.json").read_bytes())
    Document = CadDocument.from_dict(Request["document"])
    JobData = LoadJson((KRevolveInputs / "InspectJob.json").read_bytes())
    (Entry,) = (
        Record for Record in JobData["cases"] if Record["sha256"] == KRevolvePins[Plane]
    )
    Locator = Entry["source"]
    assert Request["plane"] == Entry["model"]["plane"] == Plane.lower()
    assert (
        PureWindowsPath(Locator).stem
        == Entry["model"]["name"]
        == Document.metadata["name"]
    )
    assert Locator.startswith("\\\\")
    Options = WriteOptions(
        values={
            "final_destination": Locator,
            "solidworks_classic_deflate": not Quick,
            "solidworks_quick_deflate": Quick,
        }
    )
    return Document, Request["epoch"], Options
