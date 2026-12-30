from dataclasses import dataclass as MakeDataClass

from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter


# checked references remain together so geometry cannot accidentally select another compatible body
@MakeDataClass(frozen=True, slots=True)
class MirrorProof:
    Feature: FeatureStep
    Parameters: tuple[Parameter, ...]
    Selections: tuple[Selection, ...]
    Pattern: NativeNode
    Source: NativeNode
    Target: NativeNode
    Backend: NativeNode
    PlaneRef: NativeNode
    PlaneBack: NativeNode
    Plane: NativeNode
    Count: NativeNode
    Stitch: NativeNode
    Result: NativeNode
    Anchor: NativeNode
    RecipeName: str
