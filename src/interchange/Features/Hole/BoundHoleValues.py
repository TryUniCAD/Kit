from math import pi as PiValue
from typing import Mapping as TypeMap

from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.DistanceParam import GetDistParam
from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Hole.HoleSelectionValues import GetHoleSelect
from interchange.Features.Hole.HolePoseValues import GetHolePose
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter


# linked hole controls and selected placement resolve through the same unit and ownership contract for readers validators and future geometry consumers
def GetHoleValues(
    StepValue: FeatureStep,
    Definition: BoundHole,
    Parameters: TypeMap[str, Parameter],
    Selections: TypeMap[str, Selection],
) -> tuple[float, float, float, SpaceVector, SpaceVector]:
    if (
        StepValue.kind != FeatureKind.KHole
        or StepValue.operation != BooleanOp.KCutOperation
        or StepValue.suppressed is not False
        or StepValue.sketch_id is not None
    ):
        raise ValueError(
            "bound hole requires an unsuppressed cut without an invented sketch"
        )
    Diameter = GetDistParam(
        StepValue, Definition.DiameterParameterId, Parameters, ValueKind.KLength
    )
    Depth = GetDistParam(
        StepValue, Definition.DepthParameterId, Parameters, ValueKind.KLength
    )
    TipAngle = GetDistParam(
        StepValue, Definition.TipAngleParameterId, Parameters, ValueKind.KAngle
    )
    if Diameter <= 0 or Depth <= 0 or TipAngle != PiValue:
        raise ValueError(
            "bound hole requires positive diameter depth and the qualified flat tip"
        )
    Support, Selected = GetHoleSelect(StepValue, Definition, Selections)
    if StepValue.OutputBodyIds and StepValue.OutputBodyIds != (
        Selections[Definition.BodySelectionIds[0]].query.get("result_body_id"),
    ):
        raise ValueError("bound hole output lacks its verified selected body identity")
    Position, Direction = GetHolePose(Definition, Support, Selected)
    return Diameter, Depth, TipAngle, Position, Direction
