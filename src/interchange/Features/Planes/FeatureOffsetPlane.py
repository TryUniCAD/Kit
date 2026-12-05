from dataclasses import dataclass as MakeDataClass
from typing import cast as CastValue

from interchange.Features.FeatureContract import FeatureDef


# a single live plane control must remain distinct from static offsets and two control datums
@MakeDataClass(frozen=True, slots=True)
class OffsetPlane(FeatureDef):
    SupportPlaneId: str
    ReferencePlaneId: str
    OffsetParameterId: str

    # invalid identities must fail before consumers can treat a construction as an editable plane
    def __post_init__(self) -> None:
        if (
            not all(
                isinstance(CastValue(object, Value), str) and Value.strip()
                for Value in (
                    self.SupportPlaneId,
                    self.ReferencePlaneId,
                    self.OffsetParameterId,
                )
            )
            or self.SupportPlaneId == self.ReferencePlaneId
        ):
            raise ValueError(
                "offset plane requires distinct plane identities and a control"
            )
