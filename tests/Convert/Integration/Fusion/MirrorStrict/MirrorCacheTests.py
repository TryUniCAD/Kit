import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorArchive import (
    ChangeMirrFile,
    KMirrorCases,
    KMirrorRoot,
)


# genuine archive framing must not hide a snapshot serializer redirected into the live body collection
@Pytest.mark.parametrize("Fault", ("serializer", "parent", "collection"))
def CheckMirrCache(Fault: str) -> None:
    Source = KMirrorRoot / KMirrorCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Component = Graph.OneClass("FusionComponent")
    CacheBodies = ResolveField(Graph, Component, "rCacheBodies", "Bodies")
    LiveBodies = ResolveField(Graph, Component, "rBodies", "Bodies")
    Serializer = Graph.OneClass("BRepSerializer")
    if Fault == "serializer":
        Edits = ((Serializer.ObjectId, "rBodies", LocalRef(LiveBodies.ObjectId)),)
    elif Fault == "parent":
        Edits = ((CacheBodies.ObjectId, "rParent", LocalRef(LiveBodies.ObjectId)),)
    else:
        History = Graph.OneClass("BRepHistorySerializer")
        Edits = ((CacheBodies.ObjectId, "rBRepSerializer", LocalRef(History.ObjectId)),)
    Payload = ChangeMirrFile(Source, Edits)
    _ = ReadDocument(Payload.getvalue())
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")
