from convert.adapters.base.WriteOptions import WriteOptions
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot

# neutral inputs fix the signed support and drivers independently of the archived evidence
KOffsetInputs = KMeasureRoot / "re/solidworks/v2026/corpus/planes/GeneratedOffset01"

# each authored design has separate archive digests for the two compression policies
KOffsetReport = (
    KMeasureRoot / "re/solidworks/measurements/2026/SharedOffsetPlanes01.json"
)


# the epoch and destination participate in file identity and must stay fixed across platforms
def ReadOffsetCase(
    Label: str, Quick: bool = False
) -> tuple[CadDocument, int, WriteOptions]:
    Source = KOffsetInputs / f"{Label}.json"
    Document = CadDocument.from_json(Source.read_text(encoding="utf-8"))
    Encoder = "solidworks_quick_deflate" if Quick else "solidworks_classic_deflate"
    Locator = "C:\\Kit\\Offset\\" + str(Document.metadata["name"]) + ".SLDPRT"
    Options = WriteOptions(values={"final_destination": Locator, Encoder: True})
    return Document, 1798809600, Options
