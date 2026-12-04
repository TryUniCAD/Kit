from dataclasses import dataclass as MakeDataClass
from typing import cast as CastValue

from interchange.Features.FeatureContract import FeatureDef


# wall controls must remain distinct from axial extrusion limits and ordinary solid definitions
@MakeDataClass(frozen=True, slots=True)
class ThinExtrude(FeatureDef):
    DepthParameterId: str
    FirstWallParameterId: str
    SecondWallParameterId: str
    ProfileEntityId: str
    WallMode: int
    AxialReversed: bool

    # malformed role identities must fail before document or geometry consumers can use them
    def __post_init__(self) -> None:
        Bindings = (
            self.DepthParameterId,
            self.FirstWallParameterId,
            self.SecondWallParameterId,
        )
        if (
            not all(
                isinstance(CastValue(object, Identity), str) and Identity.strip()
                for Identity in (*Bindings, self.ProfileEntityId)
            )
            or len(set(Bindings)) != 3
        ):
            raise ValueError(
                "thin extrusion requires distinct nonempty control identities"
            )
        if type(self.WallMode) is not int or self.WallMode not in (0, 1, 2):
            raise ValueError("thin extrusion wall mode is unsupported")
        if type(self.AxialReversed) is not bool:
            raise ValueError("thin extrusion axial reversal must be boolean")
