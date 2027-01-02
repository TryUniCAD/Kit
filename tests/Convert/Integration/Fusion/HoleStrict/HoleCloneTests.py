from io import BytesIO as ByteStream

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import KHoleCases, KHoleRoot
from tests.Convert.Integration.Fusion.HoleStrict.HoleCloneArchive import (
    MakeHoleClone,
)
from tests.Convert.Integration.Fusion.HoleStrict.HoleCloneFault import HoleCloneFault
from tests.Convert.Integration.Fusion.HoleStrict.SnapshotFault import SnapshotFault


# a complete duplicate source sketch may survive a save without becoming an additional physical body or a second active consumer
def CheckHoleClone() -> None:
    Original = OpenDocument(KHoleRoot / KHoleCases[0][0])
    Payload = MakeHoleClone((KHoleRoot / KHoleCases[0][0]).read_bytes())
    _ = ReadDocument(Payload)
    Document = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")
    Document.AssertValid()
    assert Document.brep == Original.brep
    assert Document.parameters == Original.parameters
    assert Document.feature_timeline == Original.feature_timeline
    assert len(Document.bodies) == 1 and not Document.diagnostics
    assert Document.bodies[0].attributes["fusion.hole.snapshot_role_records"] == (
        29,
        27,
        27,
        99,
        34,
        34,
        34,
    )


# retained geometry must remain the complete checked sketch graph rather than an arbitrary cache accepted because its body count matches
def CheckCloneShape() -> None:
    Payload = MakeHoleClone((KHoleRoot / KHoleCases[0][0]).read_bytes())
    Payload = SnapshotFault(Payload, 7)
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError, match="complete selected sketch duplicate"):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")


# source tags backlinks passive identities and full disjoint census remain mandatory at the complete framed archive boundary
@Pytest.mark.parametrize(
    "Fault", ("attribute", "owner", "shared", "passive", "allocation", "current")
)
def CheckCloneFault(Fault: str) -> None:
    Payload = MakeHoleClone((KHoleRoot / KHoleCases[0][0]).read_bytes())
    Payload = HoleCloneFault(Payload, Fault)
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")
