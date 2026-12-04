from convert.Formats.Fusion.EntityCodec.Recipes.Model.BoundFaceRecipe import (
    BoundFaceRecipe,
)
from convert.Formats.Fusion.EntityCodec.Recipes.Model.FaceRecipe import FaceRecipe


# indexed face operands must consume exactly their owned tag entries without lightweight or unresolved reference substitutions
def ReadFaceRefMut(
    Value: FaceRecipe | BoundFaceRecipe, Faces: tuple[int, ...], Consumed: set[int]
) -> int:
    if Value.LwdTagIndex != -1 or not 0 <= Value.PrimaryTagIndex < len(Faces):
        raise ValueError("Hole selected face recipe has an unsupported tag reference")
    Consumed.add(Value.PrimaryTagIndex)
    return Faces[Value.PrimaryTagIndex]
