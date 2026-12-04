from dataclasses import dataclass as MakeDataClass
from typing import cast as CastValue

from interchange.Features.FeatureContract import FeatureDef


# body translations retain live distance bindings and selected operands instead of baking a vector
@MakeDataClass(frozen=True, slots=True)
class BoundMove(FeatureDef):
    TranslationParameterIds: tuple[str, str, str]
    BodySelectionIds: tuple[str, ...]
    CoordinateSpace: str = "design"
    Copy: bool = False

    # the supported definition preserves the measured design space in place lifecycle explicitly
    def __post_init__(self) -> None:
        if self.CoordinateSpace != "design" or self.Copy is not False:
            raise ValueError(
                "bound move supports only design space in place translation"
            )
        if (
            len(CastValue(tuple[object, ...], self.TranslationParameterIds)) != 3
            or len(set(self.TranslationParameterIds)) != 3
            or not self.BodySelectionIds
            or len(set(self.BodySelectionIds)) != len(self.BodySelectionIds)
            or not all(
                isinstance(CastValue(object, Value), str) and Value.strip()
                for Value in (*self.TranslationParameterIds, *self.BodySelectionIds)
            )
        ):
            raise ValueError(
                "bound move requires three distinct controls and body picks"
            )
