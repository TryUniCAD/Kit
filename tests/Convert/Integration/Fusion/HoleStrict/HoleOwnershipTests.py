from io import BytesIO as ByteStream

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import (
    ChangeHoleFile,
    KHoleCases,
    KHoleRoot,
)
from tests.Convert.Integration.Fusion.HoleStrict.HoleOwnershipFault import (
    BodyHandleFault,
    SheetOwnerFault,
)


# complete public archive reads must reject serializer collection and passive generator ownership contradictions before publishing a solid
@Pytest.mark.parametrize(
    "Fault",
    (
        "serializer_bodies",
        "serializer_body",
        "generator_bodies",
        "generator_body",
        "collection_parent",
        "collection_serializer",
    ),
)
def CheckCacheOwner(Fault: str) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Component = Graph.OneClass("FusionComponent")
    LiveBodies = ResolveField(Graph, Component, "rBodies", "Bodies")
    Collection = ResolveField(Graph, Component, "rCacheBodies", "Bodies")
    Serializer = Graph.OneClass("BRepSerializer")
    Generator = ResolveField(
        Graph, Serializer, "topEntityPIDGenerator", "PassiveIdGenerator"
    )
    BodyValue = Graph.OneClass("Body")
    Choices = {
        "serializer_bodies": (Serializer, "rBodies", LocalRef(LiveBodies.ObjectId)),
        "serializer_body": (Serializer, "rBody", LocalRef(BodyValue.ObjectId)),
        "generator_bodies": (Generator, "rBodies", LocalRef(LiveBodies.ObjectId)),
        "generator_body": (Generator, "rBody", LocalRef(BodyValue.ObjectId)),
        "collection_parent": (Collection, "rParent", LocalRef(LiveBodies.ObjectId)),
        "collection_serializer": (Collection, "rBRepSerializer", None),
    }
    NodeValue, FieldName, Altered = Choices[Fault]
    Payload = ChangeHoleFile(Source, ((NodeValue.ObjectId, FieldName, Altered),))
    _ = ReadDocument(Payload.getvalue())
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")


# selected face roots must not bypass ancestor cycles or an undisclosed placement despite matching local face coordinates
@Pytest.mark.parametrize("RootRef", (2, 3))
@Pytest.mark.parametrize("Fault", ("shell_cycle", "lump_cycle", "translation"))
def CheckSheetOwner(RootRef: int, Fault: str) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Payload = SheetOwnerFault(Source.read_bytes(), RootRef, Fault)
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")


# a complete archive must preserve the serializer selected physical body through the terminal hole operation
def CheckFinalOwner() -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Payload = BodyHandleFault(Source.read_bytes())
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError, match="final body handle"):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")
