from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath

from typing import cast as CastValue

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset
from convert.adapters.Fusion.State.DecodeState import DecodeState
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Offsets.FaceOffset import FaceOffset
from interchange.Features.Offsets.GetOffsetValue import GetOffsetValue
from interchange.Records.RecordSource import CadSource
from tests.Convert.Integration.Fusion.Scale.AlterScaleField import AlterScaleField

# the pinned archive is an independently authored source control rather than generated fixture geometry
KOffsetSource = (
    FilePath(__file__).resolve().parents[5]
    / "re/CadCampaign20261204/FusionNative/Inputs/OffsetFaceBaseline.f3d"
)

# archive contradictions preserve valid container and typed record framing while changing an actual semantic operand
KOffsetFaults: tuple[tuple[int, str, KEntityValue], ...] = (
    (313, "value", 0.3),
    (313, "rrOwnerFeature", LocalRef(264)),
    (312, "expression", "0.7 mm"),
    (304, "isSuppressed", True),
    (304, "startModelHS", 20),
    (304, "endModelHS", 25),
    (304, "targetDataRefs", ValueSeries(())),
    (305, "trackingType", 4),
    (305, "updateFlag", 1),
    (308, "bDirReversedAgainstRefEntity", True),
    (308, "refBodies", ValueSeries(())),
    (371, "cachedEntityId", 18),
    (372, "progenitor", LocalRef(365)),
    (25, "scanOrderIndex", ValueSeries((18, 19, 17, 16))),
    (29, "mapsAreCurrent", False),
)


# a complete real archive projection must preserve live face intent selected history current topology and all native state
def CheckOffsetRead() -> None:
    Payload = KOffsetSource.read_bytes()
    assert (
        ShaDigest(Payload).hexdigest()
        == "c2adc8db664923703019ea2bdaa7fc927607d6f18c80071fd00c00f7c2394a86"
    )
    Native = ReadDocument(Payload)
    Document = ProjectOffset(
        Native,
        CadSource("fusion", str(KOffsetSource), ShaDigest(Payload).hexdigest()),
        BuildGraph(Native),
    )
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, FaceOffset)
    assert (
        len(Document.feature_timeline) == 3
        and len(Document.sketches[0].constraints) == 3
    )
    assert (
        GetOffsetValue(
            Feature,
            Feature.definition,
            {Value.id: Value for Value in Document.parameters},
            {Value.id: Value for Value in Document.selections},
        )
        == 2
    )
    assert Feature.definition.TargetBodyId == Document.bodies[0].id
    assert Document.feature_timeline[1].OutputBodyIds == Feature.OutputBodyIds
    assert Document.bodies[0].topology.volume == 9600
    assert Document.bodies[0].topology.surface_area == 3040
    assert Document.brep is not None and not Document.brep.validate(
        frozenset(Value.id for Value in Document.bodies)
    )
    assert CadDocument.from_json(Document.to_json()) == Document
    State = Document.metadata["fusion.native_state"]
    assert (
        isinstance(State, dict)
        and DecodeState(CastValue(dict[str, object], State)["model"]) == Native
    )
    assert (
        ProjectOffset(Native, Document.source, BuildGraph(Native)).to_json()
        == Document.to_json()
    )
    with Pytest.raises(ValueError):
        _ = EncodeDocument(Document)


# framed source contradictions must fail the checked archive projector without a fallback model
@Pytest.mark.parametrize("ObjectId,FieldName,Value", KOffsetFaults)
def CheckOffsetBad(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Payload = AlterScaleField(KOffsetSource, ObjectId, FieldName, Value).getvalue()
    Native = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = ProjectOffset(
            Native,
            CadSource("fusion", "", ShaDigest(Payload).hexdigest()),
            BuildGraph(Native),
        )


# the independently edited archive retains its unexplained act tail and cannot be accepted by strict projection
def CheckOffsetEdit() -> None:
    Source = KOffsetSource.with_name("OffsetFaceEditDistanceMm.f3d")
    Payload = Source.read_bytes()
    assert (
        ShaDigest(Payload).hexdigest()
        == "fa14408aa3ba1279ca2b5730e5b470f4b51cc17f41d2326316c00bcaee9d0ace"
    )
    Native = ReadDocument(Payload)
    Before = tuple(Value.BulkSlack for Value in Native.Segments)
    assert sum(map(len, Before)) == 2
    with Pytest.raises(ValueError, match="unqualified bulk stream slack"):
        _ = ProjectOffset(
            Native,
            CadSource("fusion", "", ShaDigest(Payload).hexdigest()),
            BuildGraph(Native),
        )
    assert tuple(Value.BulkSlack for Value in ReadDocument(Payload).Segments) == Before


# framed selected face cache cardinality faults must produce controlled public sdk refusals
@Pytest.mark.parametrize(
    "CacheRefs",
    (ValueSeries(()), ValueSeries((LocalRef(372), LocalRef(372)))),
)
def CheckFaceCache(CacheRefs: KEntityValue) -> None:
    Source = AlterScaleField(KOffsetSource, 305, "caches", CacheRefs)
    _ = ReadDocument(Source.getvalue())
    with Pytest.raises(ValueError):
        _ = OpenDocument(Source, source_format="fusion.f3d")
