from math import cos as Cosine, pi as HalfTurn, sin as SineAngle

from pytest import approx as Approx

from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.CapsuleReading.AssertCapShell import AssertCapShell
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import KCapsuleInputs


# the extrema extend beyond the tangency points and the top support maps local height into negative world depth
def AssertCapBody(Document: CadDocument, Support: str, Depth: float) -> None:
    _, Position, SizeValue, Length, Angle, _ = KCapsuleInputs[Support]
    Radius, Straight = SizeValue * 1000, Length * 1000
    AssertCapShell(Document, Radius)
    AlongX, AlongY = Position[0] * 1000, Position[1] * 1000
    Width = Radius + abs(Cosine(Angle)) * Straight / 2
    Height = Radius + abs(SineAngle(Angle)) * Straight / 2
    Center = (AlongX, AlongY, Depth / 2)
    Extent = (Width, Height, Depth / 2)
    if Support == "Top":
        Center = (AlongX, Depth / 2, -AlongY)
        Extent = (Width, Depth / 2, Height)
    CrossArea = HalfTurn * Radius**2 + 2 * Radius * Straight
    Perimeter = 2 * (HalfTurn * Radius + Straight)
    (Solid,) = Document.bodies
    Summary = Solid.topology
    assert Summary.volume == Approx(CrossArea * Depth, rel=1e-10)
    assert Summary.surface_area == Approx(2 * CrossArea + Perimeter * Depth, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    Bounds = Summary.bounding_box
    assert Bounds is not None
    for Point, SignValue in ((Bounds.minimum, -1), (Bounds.maximum, 1)):
        Expected = tuple(
            Origin + SignValue * Reach
            for Origin, Reach in zip(Center, Extent, strict=True)
        )
        assert (Point.x, Point.y, Point.z) == Approx(Expected, abs=1e-9)
