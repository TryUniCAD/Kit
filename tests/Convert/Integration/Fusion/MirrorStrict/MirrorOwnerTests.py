from tests.Convert.Integration.Fusion.MirrorStrict.MirrOwnerEdits import MirrOwnerEdits
import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorArchive import (
    KMirrorRoot,
    KMirrorCases,
    ChangeMirrFile,
)


# matching geometry cannot conceal another source owner defining plane occurrence identity or live driving parameter
@Pytest.mark.parametrize(
    "Fault",
    (
        "owner",
        "plane",
        "source",
        "occurrence",
        "binding",
        "status",
        "dynamic",
        "history",
    ),
)
def CheckMirrOwner(Fault: str) -> None:
    Source = KMirrorRoot / KMirrorCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Edits = MirrOwnerEdits(Graph, Fault)
    Payload = ChangeMirrFile(Source, Edits)
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")
