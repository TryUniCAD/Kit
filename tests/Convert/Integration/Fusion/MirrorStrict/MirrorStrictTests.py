from tests.Convert.Integration.Fusion.MirrorStrict.MirrorPastFault import (
    MirrorPastFault,
)
from io import BytesIO as ByteStream
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorGeomFault import (
    MirrorGeomFault,
)
from hashlib import sha256 as ShaDigest
from dataclasses import replace as Replace

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Mirrors.BoundMirror import BoundMirror
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorArchive import (
    KMirrorRoot,
    KMirrorCases,
    ChangeMirrFile,
)
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorSnapFault import (
    MirrorSnapFault,
)


# genuine archive decoding preserves checked live mirror intent and independently reconstructed distinct solids through public serialization
def CheckMirrorRead() -> None:
    Source = KMirrorRoot / KMirrorCases[0][0]
    assert ShaDigest(Source.read_bytes()).hexdigest() == KMirrorCases[0][1]
    Document = OpenDocument(Source)
    assert Document == OpenDocument(Source)
    assert not Document.diagnostics and len(Document.feature_timeline) == 3
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundMirror)
    assert Feature.OutputBodyIds == tuple(Value.id for Value in Document.bodies)
    assert len(Document.parameters) == 6 and len(Document.selections) == 2
    assert [Value.topology.volume for Value in Document.bodies] == [8000.0, 8000.0]
    assert [Value.topology.surface_area for Value in Document.bodies] == [
        2800.0,
        2800.0,
    ]
    assert Document.brep is not None and len(Document.brep.bodies) == 2
    assert len(Document.brep.vertices) == 16 and len(Document.brep.faces) == 12
    assert CadDocument.from_json(Document.to_json()) == Document
    with Pytest.raises(ValueError):
        _ = EncodeDocument(Document)


# unexplained edited act tail remains refused rather than weakening a shared semantic boundary
def CheckMirrorTail() -> None:
    with Pytest.raises(ValueError, match="unqualified bulk stream slack"):
        _ = OpenDocument(KMirrorRoot / KMirrorCases[1][0])


# fully framed native contradictions cannot acquire success from matching volumes or partial operand parsing
@Pytest.mark.parametrize(
    "ClassName,FieldName,Value",
    (
        ("DcMirrorPatternData", "Combine", True),
        ("DcMirrorPatternData", "computeType", 1),
        ("DcMirrorPatternData", "computeOption", 1),
        ("DcMirrorPatternData", "countUMax", 2),
        ("DcMirrorPatternData", "extengType", False),
        ("DcIntParameter", "value", 3),
        ("DcIntParameter", "isRoundToNearestInt", False),
        ("DcPatternSource", "isEdited", True),
        ("DRBody", "trackingType", 4),
        ("DcMirrorPattern", "isSuppressed", True),
        ("DcMirrorPattern", "endModelHS", 12),
        ("DcMirrorPattern", "isZombieFeature", True),
    ),
)
def CheckMirrFault(ClassName: str, FieldName: str, Value: int | bool) -> None:
    Source = KMirrorRoot / KMirrorCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    NodeValue = Graph.OneClass(ClassName)
    Payload = ChangeMirrFile(Source, ((NodeValue.ObjectId, FieldName, Value),))
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")


# every independent cached solid and sheet role must agree with the live source dimensions
@Pytest.mark.parametrize("RootRef", (1, 2, 3, 4))
def CheckMirrorSnap(RootRef: int) -> None:
    Payload = MirrorSnapFault((KMirrorRoot / KMirrorCases[0][0]).read_bytes(), RootRef)
    _ = ReadDocument(Payload)

    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")


# serialized mirror intent cannot lose its exact body producer output identity or live selection links
@Pytest.mark.parametrize("Fault", ("producer", "output", "selection", "operation"))
def CheckMirrGraph(Fault: str) -> None:
    Document = OpenDocument(KMirrorRoot / KMirrorCases[0][0])
    Feature = Document.feature_timeline[-1]
    if Fault == "producer":
        Feature = Replace(Feature, input_feature_ids=())
    elif Fault == "output":
        Feature = Replace(Feature, OutputBodyIds=Feature.OutputBodyIds[:1])
    elif Fault == "operation":
        Feature = Replace(Feature, operation="cut")
    else:
        Feature = Replace(Feature, selection_ids=())
    Changed = Replace(
        Document, feature_timeline=(*Document.feature_timeline[:-1], Feature)
    )
    with Pytest.raises(ValueError, match="mirror"):
        Changed.AssertValid()
    with Pytest.raises(ValueError, match="mirror"):
        CadDocument.from_json(Changed.to_json()).AssertValid()


# equal volume alone cannot authorize a displaced body that violates the selected mirror plane
def CheckMirrPlace() -> None:
    Payload = MirrorGeomFault((KMirrorRoot / KMirrorCases[0][0]).read_bytes())
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")


# valid current geometry cannot conceal an attribute reassigned to another body in the retained mirror end state
def CheckMirrPast() -> None:
    Payload = MirrorPastFault((KMirrorRoot / KMirrorCases[0][0]).read_bytes())
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")
