from pytest import approx as Approx

from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Core.SolidworksLocalBodyTests import ShellMeasures
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import ShellCase
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    GetStockBounds,
)
from tests.Convert.Solidworks.PartConversion.ShellSolid.CheckShellRim import (
    CheckShellRim,
)


# signed moments subtract the cavity directly while the unsigned loop areas count the opening twice
def CheckShellMass(Document: CadDocument, Request: ShellCase) -> None:
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    Aperture = CheckShellRim(Model, Solid, Request)
    Signed, LoopArea, Center = ShellMeasures(Model)
    LeftEdge, Bottom, Right, Upper = Request.CornersValue
    Width, Height = Right - LeftEdge, Upper - Bottom
    Depth, Inset = Request.DepthValue, Request.WallValue
    Inside = (Width - 2 * Inset) * (Height - 2 * Inset)
    Removed = Inside * (Depth - Inset)
    Volume = Width * Height * Depth - Removed
    AreaValue = 2 * (
        Width * Height
        + (Width + Height) * Depth
        + (Width + Height - 4 * Inset) * (Depth - Inset)
    )
    Expected = (
        (LeftEdge + Right) / 2,
        (Bottom + Upper) / 2,
        (Depth - Removed * Inset / Volume) / 2,
    )
    assert Aperture == Approx(Inside, rel=1e-10)
    assert Signed == Approx(Volume, rel=1e-10)
    assert LoopArea - 2 * Aperture == Approx(AreaValue, rel=1e-10)
    assert Center == Approx(Expected, abs=1e-9)
    assert Solid.topology.volume == Approx(Volume, rel=1e-10)
    assert Solid.topology.surface_area == Approx(AreaValue, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Expected, abs=1e-9)
    assert GetStockBounds(Solid) == Approx(
        (LeftEdge, Bottom, 0, Right, Upper, Depth), abs=1e-9
    )
