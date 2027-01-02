from dataclasses import dataclass as DataClass, replace as ReplaceValue
from math import isclose as IsClose

from convert.adapters.solidworks.Core.Partition.PartMass import PartMass
from convert.adapters.solidworks.Core.Partition.PartTopology import (
    ActivePartMass,
    PartTopology,
)
from interchange import TopologySummary
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.BoundingBox import BoundingBox


# the generated prism and its section measures must stay together until the reader selects the active body
@DataClass(frozen=True, slots=True)
class PrismResult:
    ModelValue: BrepModel
    Volume: float
    SurfaceArea: float
    Bounds: BoundingBox


# the extrusion area belongs only to a closed shell whose independent moments and vertex bounds agree
def PartMeasures(
    ModelValue: BrepModel | None,
    BodyId: str,
    Fallback: TopologySummary,
    Result: PrismResult | None,
) -> tuple[TopologySummary, PartMass | None]:
    Summary, Measures = ActivePartMass(
        ModelValue, PartTopology(ModelValue, BodyId, Fallback), BodyId
    )
    if (
        Result is None
        or Result.ModelValue is not ModelValue
        or Summary.volume is None
        or Summary.solid_count != 1
        or Summary.shell_count != 1
        or Summary.bounding_box != Result.Bounds
        or not IsClose(Result.Volume, Summary.volume, rel_tol=1e-10)
    ):
        return Summary, Measures
    return ReplaceValue(Summary, surface_area=Result.SurfaceArea), Measures
