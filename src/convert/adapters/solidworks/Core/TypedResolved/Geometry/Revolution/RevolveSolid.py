from math import isfinite as IsFinite

from convert.Geometry.Revolve.PolygonSweep import BuildPolySweep
from convert.Geometry.Revolve.SweepMetrics import MeasureSweep
from convert.adapters.solidworks.Archive.Construction.Geometry.PlacePoint import (
    PlacePoint,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.RevolvePlan import (
    RevolvePlan,
)
from convert.adapters.solidworks.Archive.Construction.System.PrincipalFrame import (
    PrincipalFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Revolution.SectorCenter import (
    SectorCenter,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# reversing the sweep must preserve the initial sketch and its displacement from the selected axis
def RevolveSolid(
    PlanValue: RevolvePlan, BodyId: str
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    StartU, StartV = PlanValue.AxisStart
    FinishU, FinishV = PlanValue.AxisEnd
    if (
        PlanValue.AxisValue not in ("x", "y")
        or StartU != FinishU
        or not IsFinite(FinishV)
        or FinishV - StartV < 1e-8
    ):
        raise ValueError("Principal revolution needs an ascending vertical sketch axis")
    if len(PlanValue.VerticesValue) != 4 or PlanValue.AngleValue <= 1e-8:
        raise ValueError("Principal revolution needs a rectangle and a positive angle")
    Support = PrincipalFrame(PlanValue.AxisValue)
    Sense = -1.0 if PlanValue.IsReverse else 1.0
    Origin = SpaceVector(*PlacePoint(Support, (StartU * 1000.0, StartV * 1000.0, 0.0)))
    Direction = SpaceVector(*(Sense * Value for Value in Support.AxisV))
    Radial = SpaceVector(*Support.AxisU)
    Meridian = tuple(
        ((LocalU - StartU) * 1000.0, (LocalV - StartV) * Sense * 1000.0)
        for LocalU, LocalV in PlanValue.VerticesValue
    )
    SweepArgs = (Meridian, Origin, Direction, Radial, 0.0, PlanValue.AngleValue)
    Model = BuildPolySweep(BodyId, *SweepArgs)
    Volume, AreaValue, Bounds = MeasureSweep(*SweepArgs)
    Center = SectorCenter(Meridian, Origin, Direction, Radial, PlanValue.AngleValue)
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Volume,
        surface_area=AreaValue,
        bounding_box=Bounds,
        valid=True,
    )
    return Model, Summary, Center
