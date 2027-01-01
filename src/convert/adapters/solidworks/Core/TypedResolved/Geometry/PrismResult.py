from dataclasses import dataclass as DataClass, replace as ReplaceValue
from math import isclose as IsClose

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


# the section area belongs only to a closed shell whose independent moments and vertex bounds agree
def AddPrismArea(Result: PrismResult, Summary: TopologySummary) -> TopologySummary:
    if (
        Summary.volume is None
        or Summary.solid_count != 1
        or Summary.shell_count != 1
        or Summary.bounding_box != Result.Bounds
        or not IsClose(Result.Volume, Summary.volume, rel_tol=1e-10)
    ):
        return Summary
    return ReplaceValue(Summary, surface_area=Result.SurfaceArea)
