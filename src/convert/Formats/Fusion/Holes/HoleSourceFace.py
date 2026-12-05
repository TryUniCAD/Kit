from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BoundaryUse import BoundaryUse
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BuildPlanarBody import (
    BuildPlanarBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadBodyFaces import ReadBodyFaces
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.EntityCodec.Recipes.Model.BoundFaceRecipe import (
    BoundFaceRecipe,
)
from convert.Formats.Fusion.Holes.HoleEdgeRecipe import ReadEdgeRefMut
from convert.Formats.Fusion.Holes.HoleFaceRecipe import HoleFaceRecipe
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.Holes.HoleRecipeFace import ReadFaceRefMut
from convert.Formats.Fusion.Holes.HoleSourceTags import HoleSourceTags


# complete recipe face edge and vertex incidence must close the selected predecessor perimeter before its plane can define hole placement
def HoleSourceFace(
    Graph: NativeGraph, Proof: HoleIntentProof
) -> tuple[FaceBoundary, FeatureTag]:
    _ = BuildPlanarBody(Proof.Table, Proof.BodySlot)
    Boundaries = ReadBodyFaces(Proof.Table, Proof.BodySlot)
    BodyTag, FaceTags = HoleSourceTags(Graph, Proof, Boundaries)
    Recipe, Faces = HoleFaceRecipe(Graph, Proof, BodyTag, FaceTags)
    if (
        not isinstance(Recipe.Payload, BoundFaceRecipe)
        or len(Recipe.Payload.Edges) != 4
    ):
        raise ValueError(
            "Hole support requires one complete four edge bounded face recipe"
        )
    EdgeUses: dict[int, list[tuple[int, BoundaryUse]]] = {}
    Vertices: dict[int, set[int]] = {}
    for Boundary in Boundaries:
        for UseValue in Boundary.BoundaryUses:
            EdgeUses.setdefault(UseValue.EdgeRef, []).append(
                (Boundary.FaceRef, UseValue)
            )
            Vertices.setdefault(UseValue.StartVertex, set()).add(Boundary.FaceRef)
    Consumed: set[int] = set()
    Selected = ReadFaceRefMut(Recipe.Payload, Faces, Consumed)
    Edges = tuple(
        ReadEdgeRefMut(Entry, Faces, EdgeUses, Vertices, Consumed)
        for Entry in Recipe.Payload.Edges
    )
    Boundary = next(Value for Value in Boundaries if Value.FaceRef == Selected)
    if (
        len(set(Edges)) != 4
        or set(Edges) != {Entry.EdgeRef for Entry in Boundary.BoundaryUses}
        or Consumed != set(range(len(Recipe.Tags)))
    ):
        raise ValueError(
            "Hole support recipe leaves unconsumed tags or a different owned perimeter"
        )
    return Boundary, BodyTag
