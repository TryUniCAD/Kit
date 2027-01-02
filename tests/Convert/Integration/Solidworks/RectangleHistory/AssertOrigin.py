from hashlib import sha256 as HashBytes
from json import loads as ReadRecord
from pathlib import Path as FilePath

from convert.adapters.solidworks.Container.Container import SldprtArchive
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordProvenance import ProvenanceSpan
from interchange.serialization.JsonCodec import DumpJson, LoadJson


# the reopened sketch can use a different datum from the system origin it references
def AssertOrigin(
    Document: CadDocument, Source: FilePath, Payload: bytes, SupportName: str
) -> None:
    Receipt = ReadRecord((Source.parent / "receipt.json").read_bytes())
    assert HashBytes(Payload).hexdigest() == Receipt["measurement_receipt_sha256"]
    (Pinned,) = (
        Entry for Entry in Receipt["native_files"] if Entry["file"] == Source.name
    )
    assert Document.source.sha256 == Pinned["sha256"]
    (Sketch,) = Document.sketches
    Timeline = Document.feature_timeline
    (Profile,) = (Value for Value in Timeline if Value.sketch_id == Sketch.id)
    (Origin,) = (Value for Value in Timeline if Value.name == "Origin")
    (Datum,) = (Value for Value in Timeline if Value.name == SupportName)
    PlaneId = {"Front Plane": 2, "Right Plane": 4}[SupportName]
    assert Sketch.support_plane_id == f"sldprt:plane:{PlaneId}"
    assert (Datum.id, Origin.id) == (f"sldprt:feature:{PlaneId}", "sldprt:feature:5")
    assert Origin.input_feature_ids == ("sldprt:feature:2",)
    assert Profile.input_feature_ids == (Datum.id, Origin.id)
    assert Datum.order < Origin.order < Profile.order
    (Coincidence,) = (
        Value
        for Value in Sketch.constraints
        if Value.kind == "coincident"
        and Value.attributes.get("native_origin_feature_id") == 5
    )
    assert Coincidence.provenance is not None and Profile.provenance is not None
    (SpanValue,) = Coincidence.provenance.spans
    assert SpanValue.record_kind == "sketch-origin-coincidence"
    assert SpanValue in Profile.provenance.spans
    Stream = "Contents/Config-0-ResolvedFeatures"
    Resolved = SldprtArchive.from_bytes(Source.read_bytes()).require(Stream)
    Proof = Origin.provenance
    assert Proof is not None
    assert Proof.spans[-2:] == (
        ProvenanceSpan(Stream, 5476, 4, "origin-support-reference"),
        ProvenanceSpan(Stream, 5538, 4, "origin-profile-state"),
    )
    assert int.from_bytes(Resolved[5476:5480], "little") == 2
    assert Proof.attributes["native_profile_state"] == int.from_bytes(
        Resolved[5538:5542], "little"
    )
    assert Proof.attributes["native_profile_state_meaning"] == "unclassified"
    assert LoadJson(DumpJson(Document)) == Document
