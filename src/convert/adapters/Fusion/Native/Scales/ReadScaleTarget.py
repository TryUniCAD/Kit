from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import ReadMoveTarget
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeTag import RecipeTag
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeValue import RecipeValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# selected body recipes and target caches must identify the exact predecessor within the actual local component scope
def ReadScaleTarget(
    Graph: NativeGraph, Context: ExtrudeContext, ScaleValue: NativeNode
) -> tuple[NativeNode, NativeNode, RecipeTag]:
    Target, Backend, _ = ReadMoveTarget(Graph, Context, ScaleValue)
    Parent = ResolveField(Graph, Context.Fragment, "rNodes", "DcNodes")
    RequireFields(Target, {"updateFlag": 0, "rParent": LocalRef(Parent.ObjectId)})
    SameNodes(LinkedNodes(Graph, Target, "refBodies"), ())
    Caches = LinkedNodes(Graph, Target, "caches")
    if len(Caches) != 1 or Caches[0].ClassName != "ETCachedMatrix3d":
        raise ValueError("Native Scale body target requires one identity matrix cache")
    Recipe = ResolveField(Graph, Backend, "rRecipe", "ASMRecipe").Fields["m_Recipe"]
    if not isinstance(Recipe, OptionalValue) or not isinstance(
        Recipe.Value, RecipeValue
    ):
        raise ValueError("Native Scale body recipe is not fully typed")
    return Target, Backend, Recipe.Value.Tags[0][0]
