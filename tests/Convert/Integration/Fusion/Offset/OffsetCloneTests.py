from io import BytesIO

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Integration.Fusion.Offset.OffsetArchiveTests import KOffsetSource
from tests.Convert.Integration.Fusion.Offset.OffsetCloneArchive import MakeOffsetClone
from tests.Convert.Integration.Fusion.Offset.OffsetCloneFault import AlterClone


# public sdk and neutral serialization must preserve the baseline semantics while retaining the complete additional derived source sheet
def CheckCloneRead() -> None:
    Payload = MakeOffsetClone(KOffsetSource.read_bytes())
    Native = ReadDocument(Payload)
    assert all(not Segment.BulkSlack for Segment in Native.Segments)
    Document = OpenDocument(BytesIO(Payload), source_format="fusion.f3d")
    assert Document.bodies[0].topology.volume == 9600
    assert len(Document.feature_timeline) == 3
    assert CadDocument.from_json(Document.to_json()) == Document
    assert Document.metadata["fusion.read_only"] is True


# the actual edited archive must retain its independent framing refusal after the downstream duplicate sheet rule changes
def CheckNativeEdit() -> None:
    Payload = KOffsetSource.with_name("OffsetFaceEditDistanceMm.f3d").read_bytes()
    Native = ReadDocument(Payload)
    assert tuple(len(Segment.BulkSlack) for Segment in Native.Segments) == (0, 2, 0)
    with Pytest.raises(ValueError, match="unqualified bulk stream slack"):
        _ = OpenDocument(BytesIO(Payload), source_format="fusion.f3d")


# framed semantic counterexamples must reach the actual public reader and retain controlled refusal without an alternate output
@Pytest.mark.parametrize(
    "Fault",
    (
        "geometry",
        "attribute",
        "owner",
        "shared",
        "passive",
        "allocation",
        "current",
        "region",
    ),
)
def CheckAlterClone(Fault: str) -> None:
    Payload = AlterClone(MakeOffsetClone(KOffsetSource.read_bytes()), Fault)
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(BytesIO(Payload), source_format="fusion.f3d")
