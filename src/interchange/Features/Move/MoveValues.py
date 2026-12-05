from typing import Mapping as TypeMap

from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.DistanceParam import GetDistParam
from interchange.Features.Move.FeatureBoundMove import BoundMove
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter


# current distance values must remain owned by the translating feature and its selected source bodies
def GetMoveValues(
    StepValue: FeatureStep,
    Definition: BoundMove,
    Parameters: TypeMap[str, Parameter],
    Selections: TypeMap[str, Selection],
) -> SpaceVector:
    if StepValue.kind != FeatureKind.KMove:
        raise ValueError("bound move requires a move feature")
    for Identity in Definition.BodySelectionIds:
        PickValue = Selections.get(Identity)
        if (
            Identity not in StepValue.selection_ids
            or PickValue is None
            or PickValue.query.get("kind") != "historical_body"
            or PickValue.query.get("source_feature_id")
            not in StepValue.input_feature_ids
        ):
            raise ValueError("bound move source body is missing or unlinked")
    return SpaceVector(
        *(
            GetDistParam(StepValue, Identity, Parameters, ValueKind.KLength)
            for Identity in Definition.TranslationParameterIds
        )
    )
