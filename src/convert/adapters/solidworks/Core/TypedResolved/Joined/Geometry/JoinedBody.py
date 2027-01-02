from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinFootprint import (
    JoinFootprint,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinMeasures import (
    JoinMeasures,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinShell import (
    JoinShell,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# both depths start on the front plane so only the exposed height adds material above the plate
def JoinedBody(
    BodyId: str, Plate: ThroughStock, Raised: ThroughStock
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    Outer = JoinFootprint(Plate)
    Inner = JoinFootprint(Raised)
    Thickness = Plate.DepthValue / 0.001
    Depth = Raised.DepthValue / 0.001
    if not (
        BodyId
        and IsFinite(Depth)
        and 0.0 < Thickness < Depth
        and Outer[0].x < Inner[0].x < Inner[2].x < Outer[2].x
        and Outer[0].y < Inner[0].y < Inner[2].y < Outer[2].y
    ):
        raise ValueError("joined solid requires a strictly interior raised rectangle")
    Model = JoinShell(BodyId, Outer, Inner, Thickness, Depth)
    Summary, Centroid = JoinMeasures(Model, Outer, Inner, Thickness, Depth)
    return Model, Summary, Centroid
