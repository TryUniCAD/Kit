from math import pi as HalfTurn

from pytest import approx as Approx

from convert.api.PreviewHole import SimpleHoleSpec
from interchange.Features.FeatureBody import DesignBody
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    GetStockBounds,
)


# subtracting the tool moments independently distinguishes a top entrance from an equal volume bottom pocket
def CheckHoleMass(Solid: DesignBody, Sizes: SimpleHoleSpec) -> None:
    Width, Height, Stock = Sizes.Width, Sizes.Height, Sizes.Thickness
    Depth = Stock if Sizes.BlindDepth is None else Sizes.BlindDepth
    Blank = Width * Height * Stock
    DiskArea = HalfTurn * Sizes.Diameter**2 / 4.0
    Removed = DiskArea * Depth
    Volume = Blank - Removed
    StockArea = 2.0 * (Width * Height + (Width + Height) * Stock)
    WallArea = HalfTurn * Sizes.Diameter * Depth
    LostArea = 2.0 * DiskArea if Sizes.BlindDepth is None else 0.0
    Center = (
        (Blank * Width / 2.0 - Removed * Sizes.CenterX) / Volume,
        (Blank * Height / 2.0 - Removed * Sizes.CenterY) / Volume,
        (Blank * Stock / 2.0 - Removed * (Stock - Depth / 2.0)) / Volume,
    )
    assert Solid.topology.volume == Approx(Volume, rel=1e-12)
    assert Solid.topology.surface_area == Approx(
        StockArea + WallArea - LostArea, rel=1e-12
    )
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-10)
    assert GetStockBounds(Solid) == Approx(
        (0.0, 0.0, 0.0, Width, Height, Stock), abs=1e-10
    )
