from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Sweeps.SweepLabels import (
    SweepLabels,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.CheckSweepInput import (
    CheckSweepInput,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry


# a standard sweep retains both independent exact planar curves and authored physical density
@DataClass(frozen=True, slots=True)
class SweepIntent:
    LabelsValue: SweepLabels
    SectionValue: CircleGeometry
    PathValue: ArcGeometry
    DensityValue: float

    # the cold writer admits the measured right section and front quarter arc only
    def __post_init__(self) -> None:
        CheckSweepInput(
            self.SectionValue,
            self.PathValue,
            self.DensityValue,
        )
