from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)


# the finite display extends beyond the stock and must be computed from the actual merged solid in metres
@DataClass(frozen=True, slots=True)
class AxisIntent:
    Plate: ThroughStock
    Raised: ThroughStock
    AxisName: str

    # the supported origin plate encloses the raised profile in both planar directions
    @property
    def BoundsValue(
        self,
    ) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        return (0.0, 0.0, 0.0), (*self.Plate.VerticesValue[2], self.Raised.DepthValue)
