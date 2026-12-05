from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Offsets.ReadOffsetTags import ReadOffsetTags
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BoundaryUse import BoundaryUse
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BuildPlanarBody import (
    BuildPlanarBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadBodyFaces import ReadBodyFaces
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.BoundFaceRecipe import (
    BoundFaceRecipe,
)
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeValue import RecipeValue
from convert.Formats.Fusion.Holes.HoleRecipeFace import ReadFaceRefMut
from convert.Formats.Fusion.Holes.HoleEdgeRecipe import ReadEdgeRefMut


# every bounded recipe operand must exhaust the owned predecessor face perimeter through full face and endpoint incidence
def ReadOffsetFace(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Backend: NativeNode,
    Table: LiveTable,
    BodySlot: int,
) -> FaceBoundary:
    _ = BuildPlanarBody(Table, BodySlot)
    Boundaries = ReadBodyFaces(Table, BodySlot)
    TagMap = ReadOffsetTags(Graph, Context, Table, BodySlot, Boundaries)
    Recipe, Faces = ReadOffsetNames(Graph, Backend, TagMap)
    EdgeUses: dict[int, list[tuple[int, BoundaryUse]]] = {}
    Vertices: dict[int, set[int]] = {}
    for Boundary in Boundaries:
        for UseValue in Boundary.BoundaryUses:
            EdgeUses.setdefault(UseValue.EdgeRef, []).append(
                (Boundary.FaceRef, UseValue)
            )
            Vertices.setdefault(UseValue.StartVertex, set()).add(Boundary.FaceRef)
    Consumed: set[int] = set()
    Payload = Recipe.Payload
    if not isinstance(Payload, BoundFaceRecipe) or len(Payload.Edges) != 4:
        raise ValueError("Offset requires one complete four edge bounded face recipe")
    Selected = ReadFaceRefMut(Payload, Faces, Consumed)
    Edges = tuple(
        ReadEdgeRefMut(Entry, Faces, EdgeUses, Vertices, Consumed)
        for Entry in Payload.Edges
    )
    Boundary = next(Value for Value in Boundaries if Value.FaceRef == Selected)
    if (
        len(set(Edges)) != 4
        or set(Edges) != {Value.EdgeRef for Value in Boundary.BoundaryUses}
        or Consumed != set(range(len(Recipe.Tags)))
    ):
        raise ValueError(
            "Offset selected recipe leaves unconsumed tags or a different perimeter"
        )
    return Boundary


# face naming operands resolve only within the exact component body and historical feature domain
def ReadOffsetNames(
    Graph: NativeGraph, Backend: NativeNode, TagMap: dict[FeatureTag, int]
) -> tuple[RecipeValue, tuple[int, ...]]:
    Optional = ResolveField(Graph, Backend, "rRecipe", "ASMRecipe").Fields["m_Recipe"]
    if not isinstance(Optional, OptionalValue) or not isinstance(
        Optional.Value, RecipeValue
    ):
        raise ValueError("Offset face recipe is not fully typed")
    Recipe = Optional.Value
    if (
        Recipe.Version != 3
        or Recipe.LwdTags
        or any(len(Group) != 1 for Group in Recipe.Tags)
    ):
        raise ValueError("Offset face naming recipe version or groups are unsupported")
    Selected: list[int] = []
    for Group in Recipe.Tags:
        Saved = Group[0]
        TagValue = FeatureTag(
            bytes(Saved.PrimaryId).decode("ascii"),
            Saved.OperationIds,
            Saved.SecondaryId,
            Saved.ApproachId,
        )
        if TagValue not in TagMap:
            raise ValueError("Offset recipe names another predecessor face")
        Selected.append(TagMap[TagValue])
    if len(set(Selected)) != len(Selected):
        raise ValueError("Offset face recipe repeats a face operand")
    return Recipe, tuple(Selected)
