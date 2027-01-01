from json import loads as LoadJson
from math import acos as ArcCos, sin as SineValue, tau as FullTurn

from pytest import approx as Approx

from interchange.Features.FeatureBody import DesignBody
from tests.Convert.Solidworks.PartConversion.CutSolids.MakeCutInput import KCutReports
from tests.Convert.Solidworks.StockCut.MakeCutDoc import CutCase, StockCase


# the sign of the centre clearance distinguishes a major notch from a minor one at the same chord
def CheckCutMass(Solid: DesignBody, Request: CutCase) -> float:
    Stock = Request.StocksValue[0]
    LeftEdge, Bottom, Right, Upper = Stock.CornersValue
    Width, Height, Depth = Right - LeftEdge, Upper - Bottom, Stock.DepthValue
    XValue, YValue, Radius = Request.CircleValue
    Clearance, AxisX, AxisY = min(
        (XValue - LeftEdge, 1, 0),
        (Right - XValue, -1, 0),
        (YValue - Bottom, 0, 1),
        (Upper - YValue, 0, -1),
    )
    Angle = FullTurn if Clearance > Radius else 2 * ArcCos(-Clearance / Radius)
    Chord = 0.0 if Angle == FullTurn else 2 * Radius * SineValue(Angle / 2)
    Removed = Radius**2 * (Angle - SineValue(Angle)) / 2
    Offset = Chord**3 / (12 * Removed)
    Section = Width * Height - Removed
    Perimeter = 2 * (Width + Height) + Radius * Angle - Chord
    Center = (
        (Width * Height * (LeftEdge + Right) / 2 - Removed * (XValue + AxisX * Offset))
        / Section,
        (Width * Height * (Bottom + Upper) / 2 - Removed * (YValue + AxisY * Offset))
        / Section,
        Depth / 2,
    )
    assert Solid.topology.volume == Approx(Section * Depth, rel=1e-10)
    assert Solid.topology.surface_area == Approx(
        2 * Section + Perimeter * Depth, rel=1e-10
    )
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    assert GetStockBounds(Solid) == Approx(
        (LeftEdge, Bottom, 0, Right, Upper, Depth), abs=1e-9
    )
    return Angle


# the right plane maps the first sketch coordinate to negative world height and depth to positive world width
def CheckLooseMass(Solid: DesignBody, Stock: StockCase) -> None:
    LeftEdge, Bottom, Right, Upper = Stock.CornersValue
    Width, Height, Depth = Right - LeftEdge, Upper - Bottom, Stock.DepthValue
    Center = (Depth / 2, (Bottom + Upper) / 2, -(LeftEdge + Right) / 2)
    assert Solid.topology.volume == Approx(Width * Height * Depth, rel=1e-10)
    assert Solid.topology.surface_area == Approx(
        2 * (Width * Height + Depth * (Width + Height)), rel=1e-10
    )
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    assert GetStockBounds(Solid) == Approx(
        (0, Bottom, -Right, Depth, Upper, -LeftEdge), abs=1e-9
    )


# signed extents must agree across the public solid and the independent native measurement
def GetStockBounds(Solid: DesignBody) -> tuple[float, ...]:
    Bounds = Solid.topology.bounding_box
    assert Bounds is not None
    Lower, Upper = Bounds.minimum, Bounds.maximum
    return (Lower.x, Lower.y, Lower.z, Upper.x, Upper.y, Upper.z)


# native body names follow the original stock features even when the final feature is the cut
def CheckCutReceipt(Bodies: tuple[DesignBody, ...], Request: CutCase) -> None:
    Receipt = LoadJson((KCutReports / "TwoStockColdNative01.json").read_bytes())
    Initial = Receipt["snapshots"]["initial"]["bodies"]
    for Solid, Stock in zip(Bodies, Request.StocksValue, strict=True):
        Actual = Initial[Stock.FeatureName]
        assert Actual["cut_face"] is (Solid.id == Bodies[0].id)
        assert Solid.topology.volume == Approx(Actual["volume_mm3"], rel=1e-9)
        assert Solid.topology.surface_area == Approx(Actual["area_mm2"], rel=1e-9)
        assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(
            Actual["centre_mm"], abs=1e-8
        )
        assert GetStockBounds(Solid) == Approx(Actual["box_mm"], abs=1e-8)
