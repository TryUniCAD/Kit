from dataclasses import dataclass as MakeDataClass

from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeTag import RecipeTag
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter


# verified scale inputs must remain identical across semantic projection and independent native geometry checks
@MakeDataClass(frozen=True, slots=True)
class ScaleGraphProof:
    Parameters: tuple[Parameter, ...]
    Feature: FeatureStep
    Selections: tuple[Selection, ...]
    Factors: SpaceVector
    Center: SpaceVector
    BodyTag: RecipeTag
