from convert.Formats.Fusion.EntityCodec.Model.ValuePair import ValuePair
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    RequireFields,
    ResolveField,
    SameNodes,
    EmptyFields,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    SeriesItems,
    MappingItems,
    ObjectFields,
)
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedOwners import ReadProgenitors


# body progenitors must bind exact persistent results and enumerate the same physical face names as their journal lineage
def CheckMirrProg(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Proof: MirrorProof,
    Shape: RectGeometry,
    Operations: tuple[int, int],
) -> None:
    Original, _, Sides = ReadProgenitors(Graph, Context, Shape)
    Table = ResolveField(Graph, Feature, "rProgenitorTable", "ProgenitorTable")
    Entries = SeriesItems(Table.Fields["ProgenitorTagVec"])
    if (
        len(Entries) != 1
        or not isinstance(Entries[0], ValuePair)
        or Entries[0].Second != 1
    ):
        raise ValueError("Mirror result requires one exact body progenitor")
    Result = Graph.Resolve(Entries[0].First)
    SameNodes((Original, Result), Graph.ByClass("BodyProgenitor"))
    for Owner, BodyValue in ((Original, Context.BodyNode), (Result, Proof.Result)):
        RequireFields(
            Owner,
            {
                "bodyUuid": BodyValue.Fields["persistentId"],
                "alternativeProgenitor": None,
                "rRefBodyOfTagInherit": None,
                "shareTargetBodyAddress": False,
                "centerOrder": 0,
                "rParent": None,
            },
        )
    Actual = MappingItems(Result.Fields["featureTagOccMap"])
    if len(Actual) != 3 or {
        ObjectFields(Value.First)["operationId"] for Value in Actual
    } != {int(Proof.RecipeName), *Operations}:
        raise ValueError(
            "Mirror progenitor lacks complete source and reflected operation lineage"
        )
    Names = "".join(sorted(("1", "2", *Sides)))
    for Value in Actual:
        Fields = ObjectFields(Value.First)
        if (
            Value.Second != 1
            or Fields["primary"] is not False
            or SeriesItems(Fields["facePrimIdData"]) != tuple(Names.encode("ascii"))
            or SeriesItems(Fields["facePrimIdOffsets"]) != tuple(range(len(Names) + 1))
        ):
            raise ValueError("Mirror progenitor has another face name inventory")
    RequireFields(Table, {"tagId": 2, "rParent": None})
    SketchTable = ResolveField(
        Graph, Context.SketchFeature, "rProgenitorTable", "ProgenitorTable"
    )
    EmptyFields(SketchTable, ("ProgenitorTagVec",))
    RequireFields(SketchTable, {"tagId": 1, "rParent": None})
    SameNodes(
        (
            SketchTable,
            ResolveField(Graph, Context.Extrude, "rProgenitorTable", "ProgenitorTable"),
            Table,
        ),
        Graph.ByClass("ProgenitorTable"),
    )
