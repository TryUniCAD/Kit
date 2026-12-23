from convert.Formats.Fusion.BrepCodec.Journal.Planar.BoundaryUse import BoundaryUse
from convert.Formats.Fusion.EntityCodec.Recipes.Model.EdgeRecipe import EdgeRecipe
from convert.Formats.Fusion.Holes.HoleRecipeFace import ReadFaceRefMut
from convert.Formats.Fusion.Holes.HoleVertexRecipe import ReadVertexMut


# selected source edges must resolve by both owned adjacent faces and both independently resolved endpoint incidence sets
def ReadEdgeRefMut(
    Value: EdgeRecipe,
    Faces: tuple[int, ...],
    EdgeUses: dict[int, list[tuple[int, BoundaryUse]]],
    Vertices: dict[int, set[int]],
    Consumed: set[int],
) -> int:
    if (
        (Value.PrimaryTagIndex, Value.LwdTagIndex, Value.ReferenceFaceIndex)
        != (-1, -1, -1)
        or len(Value.AdjacentFaces) != 2
        or len(Value.AdjacentVertices) != 2
    ):
        raise ValueError("Hole selected edge has an unsupported recipe form")
    PairValue = tuple(
        ReadFaceRefMut(Entry, Faces, Consumed) for Entry in Value.AdjacentFaces
    )
    if len(set(PairValue)) != 2:
        raise ValueError("Hole selected edge repeats an adjacent face")
    FacePair = (PairValue[0], PairValue[1])
    Endpoints = tuple(
        ReadVertexMut(Entry, Faces, FacePair, Vertices, Consumed)
        for Entry in Value.AdjacentVertices
    )
    if Endpoints[0] == Endpoints[1]:
        raise ValueError("Hole selected edge endpoints collapse")
    Matches = tuple(
        SlotValue
        for SlotValue, Entries in EdgeUses.items()
        if len(Entries) == 2
        and {FaceValue for FaceValue, _ in Entries} == set(FacePair)
        and {Entries[0][1].StartVertex, Entries[0][1].EndVertex} == set(Endpoints)
    )
    if len(Matches) != 1:
        raise ValueError(
            "Hole selected edge does not resolve uniquely by complete incidence"
        )
    return Matches[0]
