from math import (
    cos as Cosine,
    hypot as HypotValue,
    pi as CirclePi,
    sin as SineValue,
    tau as FullTurn,
)

from pytest import approx as Approx, mark as MarkTests

from convert import open_document as OpenDocument
from interchange.brep.Curves.BrepCurves import CircleCurve, NurbsCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, NurbsSurface
from tests.Convert.Solidworks.EllipseWriting.MakeEllipseDoc import KEllipseCases
from tests.Convert.Solidworks.PartConversion.ConicSolids.AssertSolid import AssertSolid
from tests.Convert.Solidworks.PartConversion.ConicSolids.MakeSolidInput import (
    KCircleCases,
    MakeSolidInput,
)


# reversed top bosses grow along negative y while the sketch ordinate runs along negative z
@MarkTests.parametrize("Index", range(len(KCircleCases)))
def TestCircleSolid(Index: int) -> None:
    _, (First, Second), Driver, Depth, Diameter, Reversed = KCircleCases[Index]
    Radius = Driver / 2 if Diameter else Driver
    Center = (First, -Depth / 2, -Second) if Reversed else (First, Second, Depth / 2)
    Extent = (Radius, Depth / 2, Radius) if Reversed else (Radius, Radius, Depth / 2)
    Payload, _, _ = MakeSolidInput(False, Index)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Model = AssertSolid(
        Document,
        CirclePi * Radius**2 * Depth,
        FullTurn * Radius * (Radius + Depth),
        Center,
        Extent,
        Reversed,
    )
    assert len(Model.edges) == 2 and len(Model.loops) == 4
    (Cylinder,) = (
        Value for Value in Model.surfaces if isinstance(Value, CylinderSurface)
    )
    assert Cylinder.radius == Approx(Radius, abs=1e-9)
    assert len(Model.curves) == 2
    for Curve in Model.curves:
        assert isinstance(Curve, CircleCurve) and Curve.radius == Approx(
            Radius, abs=1e-9
        )
        Station = Curve.center
        assert (Station.x, Station.z if Reversed else Station.y) == Approx(
            (First, -Second if Reversed else Second), abs=1e-9
        )
    for EdgeValue in Model.edges:
        assert EdgeValue.start_vertex_id == EdgeValue.end_vertex_id
        assert (EdgeValue.start_parameter, EdgeValue.end_parameter) == (0.0, FullTurn)


# signed major stations locate the seam while independent angular quadrature checks the swept wall area
@MarkTests.parametrize("Index", range(len(KEllipseCases)))
def TestEllipSolid(Index: int) -> None:
    _, (First, Second), (AxisX, AxisY), (Major, Minor), Depth = KEllipseCases[Index]
    AngleStep = FullTurn / 128
    Perimeter = AngleStep * sum(
        HypotValue(
            Major * SineValue(AngleStep * Sample), Minor * Cosine(AngleStep * Sample)
        )
        for Sample in range(128)
    )
    CapArea = CirclePi * Major * Minor
    Extent = (
        HypotValue(Major * AxisX, Minor * AxisY),
        HypotValue(Major * AxisY, Minor * AxisX),
        Depth / 2,
    )
    Payload, _, _ = MakeSolidInput(True, Index)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Model = AssertSolid(
        Document,
        CapArea * Depth,
        2 * CapArea + Perimeter * Depth,
        (First, Second, Depth / 2),
        Extent,
    )
    assert len(Model.edges) == len(Model.loops) == 3
    assert len(Model.pcurves) == len(Model.coedges) == 6
    assert all(Usage.pcurve_id for Usage in Model.coedges)
    assert sum(isinstance(Value, NurbsSurface) for Value in Model.surfaces) == 1
    RimCurves = tuple(Curve for Curve in Model.curves if isinstance(Curve, NurbsCurve))
    assert len(RimCurves) == 2
    for Curve in RimCurves:
        assert Curve.degree == 2 and len(Curve.control_points) == 9
        assert Curve.weights[1::2] == Approx((0.5**0.5,) * 4)
        Start = Curve.control_points[0]
        assert (Start.x, Start.y) == Approx(
            (First + Major * AxisX, Second + Major * AxisY), abs=1e-9
        )
    assert sorted(Vertex.point.z for Vertex in Model.vertices) == Approx(
        (0.0, Depth), abs=1e-9
    )
