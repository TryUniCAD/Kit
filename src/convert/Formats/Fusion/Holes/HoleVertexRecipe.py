from convert.Formats.Fusion.EntityCodec.Recipes.Model.EdgeRecipe import EdgeRecipe
from convert.Formats.Fusion.EntityCodec.Recipes.Model.VertexRecipe import VertexRecipe
from convert.Formats.Fusion.Holes.HoleRecipeFace import ReadFaceRefMut


# source endpoint identity follows complete three face incidence rather than stored coordinates or a coincidentally matching vertex number
def ReadVertexMut(
    Value: VertexRecipe[EdgeRecipe],
    Faces: tuple[int, ...],
    PairValue: tuple[int, int],
    Vertices: dict[int, set[int]],
    Consumed: set[int],
) -> int:
    if (
        Value.PrimaryTagIndex != -1
        or Value.AdjacentEdges
        or Value.UvOrders
        or len(Value.AdjacentFaces) != 3
    ):
        raise ValueError("Hole selected endpoint has an unsupported recipe form")
    Neighbors = tuple(
        ReadFaceRefMut(Entry, Faces, Consumed) for Entry in Value.AdjacentFaces
    )
    if len(set(Neighbors)) != 3 or not set(PairValue) <= set(Neighbors):
        raise ValueError("Hole selected endpoint face incidence disagrees")
    Matches = tuple(
        SlotValue for SlotValue, Owners in Vertices.items() if Owners == set(Neighbors)
    )
    if len(Matches) != 1:
        raise ValueError(
            "Hole selected endpoint does not resolve uniquely by owned faces"
        )
    return Matches[0]
