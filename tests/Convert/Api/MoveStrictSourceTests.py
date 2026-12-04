from dataclasses import replace as Replace

import pytest as Pytest

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Moves.SelectMove import SelectMove
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.EntityCodec.Model.ValueObject import ValueObject
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.Features.Move.FeatureBoundMove import BoundMove
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import (
    ChangeField,
    KMoveCases,
    KMoveRoot,
)
from tests.Convert.FusionRead import OpenResearch


# genuine archive source validation retains the three actual relations and the original arbitrary annotation
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Distance,StartState,EndState", KMoveCases)
def CheckSeedRoles(
    Sample: str, Checksum: str, Distance: float, StartState: int, EndState: int
) -> None:
    _ = Checksum, Distance, StartState, EndState
    Model = ReadDocument((KMoveRoot / Sample).read_bytes())
    Graph = BuildGraph(Model)
    Context, MoveValue = SelectMove(Graph)
    Proof, Shape = ReadMoveSketch(Graph, Context)
    assert MoveValue.ClassName == "DcMoveFeature"
    assert len(Proof.Rules) == 1 and len(Proof.Dimensions) == 2
    assert tuple(str(Value.kind) for Value in Proof.Relations) == (
        "coincident",
        "distance_x",
        "distance_y",
    )
    assert (Shape.Width, Shape.Depth) == (40, 20)
    assert len({Value.Identity for Value in Proof.Parameters}) == 2
    Nodes, Attributes = ReadMoveAttrs(Graph)
    assert len(Nodes) == 5 and len(Attributes) == 1
    assert (
        Attributes[0]["group"] == "KitCapture"
        and Attributes[0]["name"] == "AuthoringCalls"
    )
    assert Attributes[0]["value"] == Graph.OneClass("APIAttribute").Fields["value"]


# a malformed genuine source cannot gain extra implied constraints or annotation truth through strict validation
@KRequiresCodec
@Pytest.mark.parametrize(
    "ObjectId,FieldName,Value",
    (
        (243, "constraintType", 0),
        (254, "constraintType", 4194304),
        (254, "dcParameter", LocalRef(246)),
        (345, "owningRootEntityName", "X" * len("APIAttributeDocRoot")),
    ),
)
def CheckSrcGuard(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Stream = ChangeField(KMoveRoot / KMoveCases[0][0], ObjectId, FieldName, Value)
    Graph = BuildGraph(ReadDocument(Stream.getvalue()))
    with Pytest.raises(ValueError):
        Context, _ = SelectMove(Graph)
        _ = ReadMoveSketch(Graph, Context)
        _ = ReadMoveAttrs(Graph)


# saved dimension length must measure the live source endpoints rather than merely carrying a plausible caption
@KRequiresCodec
def CheckNoteLength() -> None:
    Source = KMoveRoot / KMoveCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Context, _ = SelectMove(Graph)
    Proof, _ = ReadMoveSketch(Graph, Context)
    Dimension = Proof.Dimensions[1]
    Value = Dimension.Fields["LinearDimensionInfo"]
    assert isinstance(Value, ValueObject)
    Changed = Replace(
        Value,
        Groups=tuple(
            Replace(
                Group,
                Fields=tuple(
                    Replace(Field, Value=3.0) if Field.FieldName == "length" else Field
                    for Field in Group.Fields
                ),
            )
            for Group in Value.Groups
        ),
    )
    Stream = ChangeField(Source, Dimension.ObjectId, "LinearDimensionInfo", Changed)
    Mutated = BuildGraph(ReadDocument(Stream.getvalue()))
    with Pytest.raises(ValueError, match="geometry or parameter"):
        Selected, _ = SelectMove(Mutated)
        _ = ReadMoveSketch(Mutated, Selected)


# arbitrary historical annotation text must be retained without changing actual saved move parameters
@KRequiresCodec
def CheckAttrText() -> None:
    Source = KMoveRoot / KMoveCases[1][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Attribute = Graph.OneClass("APIAttribute")
    Value = Attribute.Fields["value"]
    assert isinstance(Value, str)
    Replacement = "x" * len(Value)
    Stream = ChangeField(Source, Attribute.ObjectId, "value", Replacement)
    Mutated = BuildGraph(ReadDocument(Stream.getvalue()))
    _, Attributes = ReadMoveAttrs(Mutated)
    assert Attributes[0]["value"] == Replacement
    _ = Stream.seek(0)
    Document = OpenResearch(Stream, StrictMode=False)
    assert isinstance(Document.feature_timeline[-1].definition, BoundMove)
    Driver = next(Value for Value in Document.parameters if Value.name == "dx_mm")
    assert Driver.value.value == 1.5
