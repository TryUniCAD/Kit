from json import loads as LoadJson
from math import pi as PiValue, tau as FullTurn

from pytest import approx as Approx

from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Curves.BrepPcurves import CirclePcurve, LinePcurve
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface, TorusSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Features.FeatureBody import DesignBody
from tests.Convert.Solidworks.PartConversion.SweepSolid.MakeSweepInput import (
    KSweepReports,
)


# the spatial rim and its two planar and toroidal trims must describe the same closed circular boundary
def CheckSweepRims(Model: BrepModel, Radius: float) -> None:
    assert len(Model.loops) == len(Model.coedges) == len(Model.pcurves) == 4
    assert all(Usage.pcurve_id for Usage in Model.coedges)
    assert len(Model.curves) == 2
    for Curve in Model.curves:
        assert isinstance(Curve, CircleCurve) and Curve.radius == Approx(Radius)
    for Vertex in Model.vertices:
        assert Vertex.attributes["periodic_seam"] is True
    for EdgeValue in Model.edges:
        assert EdgeValue.start_vertex_id == EdgeValue.end_vertex_id
        assert (EdgeValue.start_parameter, EdgeValue.end_parameter) == (0.0, FullTurn)
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    Radii = [Curve.radius for Curve in Model.pcurves if isinstance(Curve, CirclePcurve)]
    assert Radii == Approx((Radius, Radius))
    Stations = sorted(
        (Curve.origin.x, Curve.direction.y)
        for Curve in Model.pcurves
        if isinstance(Curve, LinePcurve)
    )
    assert Stations == [(0.0, 1.0), (PiValue / 2, -1.0)]


# the section begins at the origin and reaches the second cap after one quarter turn
def AssertSweep(
    Model: BrepModel, Solid: DesignBody, Radius: float, Major: float
) -> None:
    assert Model.validate(frozenset((Solid.id,))) == ()
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    Summary = Solid.topology
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert Summary.face_count == len(Model.faces) == 3
    assert Summary.edge_count == len(Model.edges) == 2
    assert Summary.vertex_count == len(Model.vertices) == 2
    (Torus,) = (
        Surface for Surface in Model.surfaces if isinstance(Surface, TorusSurface)
    )
    assert (Torus.major_radius, Torus.minor_radius) == Approx((Major, Radius), abs=1e-9)
    assert (Torus.center.x, Torus.center.y, Torus.center.z) == Approx(
        (0, Major, 0), abs=1e-9
    )
    Planes = [
        Surface for Surface in Model.surfaces if isinstance(Surface, PlaneSurface)
    ]
    assert sorted(
        (Plane.normal.x, Plane.normal.y, Plane.normal.z) for Plane in Planes
    ) == [(-1, 0, 0), (0, 1, 0)]
    for Plane in Planes:
        Normal, Origin = Plane.normal, Plane.origin
        Station = Major * Normal.y
        assert (Origin.x, Origin.y, Origin.z) == Approx((Station, Station, 0), abs=1e-9)
    CheckSweepRims(Model, Radius)
    Bounds = Summary.bounding_box
    assert Bounds is not None
    Lower, Upper = Bounds.minimum, Bounds.maximum
    assert (Lower.x, Lower.y, Lower.z) == Approx((0, -Radius, -Radius), abs=1e-9)
    assert (Upper.x, Upper.y, Upper.z) == Approx(
        (Major + Radius, Major, Radius), abs=1e-9
    )


# recorded native mass properties provide an independent check on the two disclosed solids and their unit conversions
def CheckSweepMass(Solid: DesignBody, Index: int) -> None:
    Receipt = LoadJson((KSweepReports / "SdkStandardSweepReceipt01.json").read_bytes())
    Initial = Receipt["cases"][Index]["states"][0]
    assert Initial["stage"] == "initial"
    assert Solid.topology.face_count == Initial["faces"]
    assert Solid.topology.volume == Approx(Initial["volume_m3"] * 1e9, rel=1e-9)
    assert Solid.topology.surface_area == Approx(Initial["area_m2"] * 1e6, rel=1e-9)
    Center = tuple(Value * 1000 for Value in Initial["com_m"])
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-8)
    assert Solid.attributes["solidworks.body_mass_kg"] == Approx(
        Initial["mass_kg"], rel=1e-9
    )
