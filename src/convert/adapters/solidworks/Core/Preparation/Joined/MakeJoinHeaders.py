from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Header.MakeRootLog import (
    MakeRootLog,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireNode,
)
from convert.adapters.solidworks.Core.Preparation.Joined.JoinGraph import JoinGraph


# the two physical headers must record the same creation events for both independent depth owners
def MakeJoinHeaders(
    Graph: JoinGraph, Recipe: PartBuildInput
) -> tuple[ArchiveNode, ArchiveNode, ArchiveNode]:
    Headers = MakePartHeaders(Graph.SystemValue, Recipe, Graph.Allocator)
    BindJoinLogsMut(Graph, Recipe, Headers)
    return Headers


# the same headers used to resolve the plane wrappers must also name the two bosses and every later feature
def BindJoinLogsMut(
    Graph: JoinGraph,
    Recipe: PartBuildInput,
    Headers: tuple[ArchiveNode, ArchiveNode, ArchiveNode],
    *Following: ArchiveNode,
) -> None:
    System = Graph.SystemValue
    Features = (
        tuple(BossValue.FeatureValue for BossValue in Graph.BossValues) + Following
    )
    if len(set(Features)) != len(Features) or any(
        Owner.FieldsValue.get("owner") is not System.RootValue
        or Graph.Allocator.Allocations.get((Owner, "f08"))
        != FieldInt(Owner.FieldsValue, "f08")
        for Owner in Features
    ):
        raise ValueError("joined headers require both allocated extrusion owners")
    for Header in Headers[:2]:
        Events = RequireNode(Header.FieldsValue["f20"], "suObList")
        Original = Events.FieldsValue.get("items")
        if not isinstance(Original, tuple):
            raise ValueError("missing part creation history")
        (First,) = CastValue(tuple[object, ...], Original)
        Events.FieldsValue["items"] = (
            First,
            *(MakeRootLog(Owner, Recipe.HeaderValue) for Owner in Features),
        )
