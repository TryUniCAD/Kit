from collections.abc import Mapping
from typing import Mapping as TypeMap

from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection


# historical hole selections require explicit roles and one shared source body recipe state rather than membership alone
def GetHoleSelect(
    StepValue: FeatureStep, Definition: BoundHole, Selections: TypeMap[str, Selection]
) -> tuple[Selection, Selection]:
    Identities = (
        *Definition.BodySelectionIds,
        Definition.SupportSelectionId,
        Definition.PositionSelectionId,
    )
    if len(Definition.BodySelectionIds) != 1 or any(
        Identity not in StepValue.selection_ids or Identity not in Selections
        for Identity in Identities
    ):
        raise ValueError(
            "bound hole requires one linked historical body support and point"
        )
    BodyValue = Selections[Definition.BodySelectionIds[0]]
    Support = Selections[Definition.SupportSelectionId]
    Position = Selections[Definition.PositionSelectionId]
    Source = BodyValue.query.get("source_feature_id")
    Identity = BodyValue.query.get("source_body_identity")
    if (
        BodyValue.query.get("kind") != "historical_body"
        or not isinstance(Source, str)
        or Source not in StepValue.input_feature_ids
        or not isinstance(Identity, Mapping)
        or not Identity
    ):
        raise ValueError("bound hole body has no exact historical source lineage")
    if (
        Support.query.get("kind") != "historical_face"
        or Support.query.get("body_selection_id") != BodyValue.id
        or Support.query.get("source_feature_id") != Source
        or Support.query.get("source_body_identity") != Identity
    ):
        raise ValueError(
            "bound hole support belongs to another role body recipe or source state"
        )
    if (
        Position.query.get("kind") != "point_on_historical_face"
        or Position.query.get("position_mode") != "non_associative_point"
        or Position.query.get("support_selection_id") != Support.id
        or Position.query.get("source_feature_id") != Source
        or Position.query.get("source_body_identity") != Identity
    ):
        raise ValueError(
            "bound hole position has another association support or historical source"
        )
    return Support, Position
