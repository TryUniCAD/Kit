from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest
from io import BytesIO as ByteStream

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.Holes.SelectHole import SelectHole
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.Hole.BoundHoleValues import GetHoleValues
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import (
    ChangeHoleFile,
    KHoleCases,
    KHoleRoot,
)
from tests.Convert.FusionRead import OpenResearch
from tests.Convert.Integration.Fusion.HoleStrict.SnapshotFault import SnapshotFault


# a complete genuine source archive must preserve its live hole and measured current solid through strict public sdk replay
def CheckHoleStrict() -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    assert ShaDigest(Source.read_bytes()).hexdigest() == KHoleCases[0][1]
    Document = OpenDocument(Source)
    assert Document == OpenDocument(Source)
    assert len(Document.bodies) == 1 and Document.brep is not None
    assert len(Document.feature_timeline) == 3 and not Document.diagnostics
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundHole)
    assert Feature.OutputBodyIds == (Document.bodies[0].id,)
    assert Document.bodies[0].final_feature_id == Feature.id
    assert (
        len(Document.brep.vertices),
        len(Document.brep.edges),
        len(Document.brep.faces),
        len(Document.brep.loops),
    ) == (10, 14, 8, 10)
    assert Document.bodies[0].topology.volume == Pytest.approx(7858.628330588459)
    assert Document.bodies[0].topology.surface_area == Pytest.approx(2894.2477796076937)
    assert Document.bodies[0].attributes["fusion.hole.snapshot_role_records"] == (
        29,
        27,
        27,
        99,
        34,
        34,
    )
    assert CadDocument.from_json(Document.to_json()) == Document
    with Pytest.raises(ValueError):
        _ = EncodeDocument(Document)


# independently native edited saves must retain their exact tail refusal until the retained storage interval is understood
@Pytest.mark.parametrize("CaseIndex", (1, 2))
def CheckHoleTail(CaseIndex: int) -> None:
    with Pytest.raises(
        ValueError,
        match="Native Hole strict projection retains unqualified bulk stream slack",
    ):
        _ = OpenDocument(KHoleRoot / KHoleCases[CaseIndex][0])


# all six real cache roles must agree with the source instead of being accepted merely because typed records parse
@Pytest.mark.parametrize("RootRef", (1, 2, 3, 4, 5, 6))
def CheckHoleCaches(RootRef: int) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Payload = SnapshotFault(Source.read_bytes(), RootRef)
    _ = ReadDocument(Payload)
    with Pytest.raises(ValueError):
        _ = OpenDocument(ByteStream(Payload), source_format="fusion.f3d")


# result lineage must remain explicit after the genuine strict archive has supplied its checked hole and body
@Pytest.mark.parametrize("Fault", ("missing", "mismatch", "multiple"))
def CheckHoleResult(Fault: str) -> None:
    Document = OpenDocument(KHoleRoot / KHoleCases[0][0])
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundHole)
    Selected = {Value.id: Value for Value in Document.selections}
    BodyValue = Selected[Feature.definition.BodySelectionIds[0]]
    Query = dict(BodyValue.query)
    if Fault == "missing":
        _ = Query.pop("result_body_id")
    elif Fault == "mismatch":
        Query["result_body_id"] = "another-body"
    else:
        Feature = Replace(
            Feature, OutputBodyIds=(*Feature.OutputBodyIds, "another-body")
        )
    Selected[BodyValue.id] = Replace(BodyValue, query=Query)
    assert isinstance(Feature.definition, BoundHole)
    with Pytest.raises(ValueError, match="output"):
        _ = GetHoleValues(
            Feature,
            Feature.definition,
            {Value.id: Value for Value in Document.parameters},
            Selected,
        )


# partial source intent cannot acquire a current output without the independently checked result identity
def CheckPartialOut() -> None:
    Document = OpenResearch(KHoleRoot / KHoleCases[0][0], StrictMode=False)
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundHole)
    with Pytest.raises(ValueError, match="output"):
        _ = GetHoleValues(
            Replace(Feature, OutputBodyIds=("invented",)),
            Feature.definition,
            {Value.id: Value for Value in Document.parameters},
            {Value.id: Value for Value in Document.selections},
        )


# decoded parameters and selected support must not mask a contradictory actual native hole branch
@Pytest.mark.parametrize(
    "FieldName,Value",
    (
        ("holeType", 1),
        ("bThroughAll", True),
        ("isFlipDir", True),
        ("originRefType", 1),
        ("fastenerFamily", "changed"),
    ),
)
def CheckHoleBranch(FieldName: str, Value: int | bool | str) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    _, HoleValue = SelectHole(BuildGraph(ReadDocument(Source.read_bytes())))
    Payload = ChangeHoleFile(Source, ((HoleValue.ObjectId, FieldName, Value),))
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")
