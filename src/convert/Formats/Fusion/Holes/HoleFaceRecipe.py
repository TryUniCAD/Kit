from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.BodyRecipe import BodyRecipe
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeValue import RecipeValue
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# typed body and support recipe operands must name the exact predecessor tags within its actual local component domain
def HoleFaceRecipe(
    Graph: NativeGraph,
    Proof: HoleIntentProof,
    BodyTag: FeatureTag,
    FaceTags: dict[FeatureTag, int],
) -> tuple[RecipeValue, tuple[int, ...]]:
    BodyRecipeNode = ResolveField(Graph, Proof.Backend, "rRecipe", "ASMRecipe")
    Optional = ResolveField(Graph, Proof.PointRef, "rRecipe", "ASMRecipe").Fields[
        "m_Recipe"
    ]
    BodyOptional = BodyRecipeNode.Fields["m_Recipe"]
    if (
        not isinstance(Optional, OptionalValue)
        or not isinstance(Optional.Value, RecipeValue)
        or ResolveField(Graph, Proof.AxisRef, "rRecipe", "ASMRecipe").Fields["m_Recipe"]
        != Optional
        or not isinstance(BodyOptional, OptionalValue)
        or not isinstance(BodyOptional.Value, RecipeValue)
    ):
        raise ValueError(
            "Hole point axis or body selection lacks its complete matching typed recipe"
        )
    Recipe = Optional.Value
    BodyValue = BodyOptional.Value
    if (
        BodyValue.Version != 3
        or BodyValue.LwdTags
        or len(BodyValue.Tags) != 1
        or len(BodyValue.Tags[0]) != 1
        or not isinstance(BodyValue.Payload, BodyRecipe)
        or (BodyValue.Payload.PrimaryTagIndex, BodyValue.Payload.LwdTagIndex) != (0, -1)
    ):
        raise ValueError("Hole historical body recipe is outside its qualified grammar")
    BodyLabel = BodyValue.Tags[0][0]
    if (
        bytes(BodyLabel.PrimaryId).decode("ascii"),
        BodyLabel.OperationIds,
        BodyLabel.SecondaryId,
        BodyLabel.ApproachId,
    ) != (
        BodyTag.PrimaryId,
        BodyTag.OperationIds,
        BodyTag.SecondaryId,
        BodyTag.ApproachId,
    ):
        raise ValueError("Hole whole body recipe selects another historical body")
    Component = Graph.OneClass("DcComponent")
    RequireFields(
        Component, {"rFusionComponent": LocalRef(Proof.Context.Component.ObjectId)}
    )
    Entries = MappingItems(Proof.Backend.Fields["operIdTypeMap"])
    if len(Entries) != 1 or (Entries[0].First, Entries[0].Second) != (
        int(BodyTag.PrimaryId),
        Component.ObjectId,
    ):
        raise ValueError("Hole body recipe operation map has another component owner")
    if (
        Recipe.Version != 3
        or Recipe.LwdTags
        or any(len(Group) != 1 for Group in Recipe.Tags)
    ):
        raise ValueError("Hole support recipe version or naming groups are unsupported")
    Selected: list[int] = []
    for Group in Recipe.Tags:
        Saved = Group[0]
        TagValue = FeatureTag(
            bytes(Saved.PrimaryId).decode("ascii"),
            Saved.OperationIds,
            Saved.SecondaryId,
            Saved.ApproachId,
        )
        if TagValue not in FaceTags:
            raise ValueError(
                "Hole recipe tag does not identify an owned predecessor face"
            )
        Selected.append(FaceTags[TagValue])
    if len(set(Selected)) != len(Selected):
        raise ValueError("Hole support recipe repeats a face operand")
    return Recipe, tuple(Selected)
