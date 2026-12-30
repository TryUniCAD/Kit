from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as RaisesError

from convert import open_document as OpenDocument
from tests.Research.Archives.FusionState.TrackingProfile import CheckTracking
from tests.Research.Archives.FusionState.TrackingNames import CheckNameGuards
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems


# saved body attribute controls bind each tracking recipe to its actual body and recorded api owner
@MarkTests.parametrize(
    "CaseName",
    (
        "08-body",
        "10-mixed-owners",
        "12-independent-unicode",
        "13-independent-repeated-key",
    ),
)
def TestBodyTracks(CaseName: str) -> None:
    RootPath = FilePath(__file__).parents[4]
    Corpus = RootPath / "re/CadCampaign20261204/FusionAttributes"
    Source = Corpus / "Corpus" / f"{CaseName}.f3d"
    RawValue = Source.read_bytes()
    Model = ReadDocument(RawValue)
    Graph = BuildGraph(Model)
    Indexed, _ = ReadIndexed(RawValue)
    assert (
        tuple(EmitDocSegment(Segment) for Segment in Model.Segments) == Indexed.Streams
    )
    Observation = next(
        Value
        for Value in LoadJson((Corpus / "NativeObservations.json").read_bytes())[
            "cases"
        ]
        if Value["id"] == CaseName
    )
    Expected = sorted(
        (Value["group"], Value["name"], Value["value"])
        for Value in (
            *Observation["attributes_reopened"],
            *Observation.get("additional_owner_attributes_reopened", {}).get(
                "body", ()
            ),
        )
        if Value["parent_object_type"] == "adsk::fusion::BRepBody"
    )
    Actual: list[tuple[object, object, object]] = []
    for Owner in Graph.ByClass("APIEntityAttributeOwner"):
        if Owner.Fields["owningObjectType"] != "adsk::fusion::BRepBody":
            continue
        Tracked = Graph.Resolve(Owner.Fields["owningObjectPath"])
        Element = Graph.Resolve(Tracked.Fields["m_rTrackedElement"])
        Recipe = Graph.Resolve(Element.Fields["m_rRecipe"])
        BodyNode = Graph.ResolveId(Recipe.Fields["m_entityId"])
        assert (
            Tracked.ClassName,
            Element.ClassName,
            Recipe.ClassName,
            BodyNode.ClassName,
        ) == ("TrackedEntity", "TrackedNsEntity", "EntityRecipe", "Body")
        for Reference in SeriesItems(Owner.Fields["attributes"]):
            Attribute = Graph.Resolve(Reference)
            assert Graph.Resolve(Attribute.Fields["owner"]) == Owner
            Actual.append(
                (
                    Attribute.Fields["group"],
                    Attribute.Fields["name"],
                    Attribute.Fields["value"],
                )
            )
    assert sorted(Actual, key=repr) == sorted(Expected, key=repr) and Expected
    with RaisesError(ValueError, match="Unmodeled native Fusion semantic entity class"):
        _ = OpenDocument(Source)
    CheckTracking(Model)
    CheckNameGuards(Model)
