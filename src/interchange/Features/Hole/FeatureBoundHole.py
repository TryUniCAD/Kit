from dataclasses import dataclass as MakeDataClass
from typing import cast as CastValue

from interchange.Features.FeatureContract import FeatureDef
from interchange.Features.FeatureExtrude import ExtrudeEnd
from interchange.geometry.Models.VectorSpace import SpaceVector


# bound holes retain actual controls and selected support without losing placement association or physical drilling direction
@MakeDataClass(frozen=True, slots=True)
class BoundHole(FeatureDef):
    DiameterParameterId: str
    DepthParameterId: str
    TipAngleParameterId: str
    BodySelectionIds: tuple[str, ...]
    SupportSelectionId: str
    PositionSelectionId: str
    Direction: SpaceVector
    EndCondition: ExtrudeEnd | str
    PositionMode: str

    # the supported hole contract requires distinct explicit controls and selections without inventing unmeasured placement or termination defaults
    def __post_init__(self) -> None:
        Controls = (
            self.DiameterParameterId,
            self.DepthParameterId,
            self.TipAngleParameterId,
        )
        Selections = (
            *self.BodySelectionIds,
            self.SupportSelectionId,
            self.PositionSelectionId,
        )
        if (
            self.EndCondition != ExtrudeEnd.KBlind
            or self.PositionMode != "non_associative_point"
        ):
            raise ValueError(
                "bound hole supports only explicit blind nonassociative point placement"
            )
        if (
            len(set(Controls)) != 3
            or not self.BodySelectionIds
            or len(set(Selections)) != len(Selections)
            or not all(
                isinstance(CastValue(object, Value), str) and Value.strip()
                for Value in (*Controls, *Selections)
            )
        ):
            raise ValueError(
                "bound hole requires distinct nonempty control and selection identities"
            )
