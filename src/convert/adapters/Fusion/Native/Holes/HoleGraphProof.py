from dataclasses import dataclass as MakeDataClass

from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter


# checked source bindings and selected historical operands accompany the final geometric proof as one immutable result
@MakeDataClass(frozen=True, slots=True)
class HoleGraphProof:
    Source: HoleIntentProof
    Parameters: tuple[Parameter, ...]
    Feature: FeatureStep
    Selections: tuple[Selection, ...]
    Shape: HoleShape
