from math import cos as Cosine, pi as HalfTurn, sin as SinValue

from pytest import approx as NearValue, mark as TestMark

from convert.api.HingePlane import HingePlane, HingeView
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.HingePlane.OpenHinge import OpenHinge


# ordered corners distinguish the selected right plane from the mirrored orientation on the same axis
def AssertHingeView(Document: CadDocument, Result: HingeView, Angle: float) -> None:
    _, Upper, Right = Document.support_planes
    Hinge = Document.feature_timeline[-1]
    assert Result.SourceDigest == Document.source.sha256
    assert (Result.AxisId, Result.TopId, Result.RightId) == (
        Hinge.id,
        Upper.id,
        Right.id,
    )
    assert Result.AngleRad == Angle
    Horizontal = SpaceVector(0.0, 0.0, -1.0)
    Frame = Result.FrameMm
    assert Frame.origin == SpaceVector(0.0, 0.0, 0.0) and Frame.x_axis == Horizontal
    SinAngle, CosAngle = SinValue(Angle), Cosine(Angle)
    Vertical = Frame.y_axis
    assert (Vertical.x, Vertical.y, Vertical.z) == NearValue(
        (SinAngle, CosAngle, 0.0), abs=1e-14
    )
    for Normal in (Frame.z_axis, Result.Direction):
        assert (Normal.x, Normal.y, Normal.z) == NearValue(
            (CosAngle, -SinAngle, 0.0), abs=1e-14
        )
    UpperU, LowerU, UpperV, LowerV = Result.BordersMm
    Perimeter = ((LowerU, UpperV), (UpperU, UpperV), (UpperU, LowerV), (LowerU, LowerV))
    for Corner, (Along, Across) in zip(Result.CornersMm, Perimeter, strict=True):
        assert (Corner.x, Corner.y, Corner.z) == NearValue(
            (Across * SinAngle, Across * CosAngle, -Along), abs=5e-14
        )


# three distinct measured heights expose sizing from the principal plate dimensions instead of the finite axis
@TestMark.parametrize("IncludeBrep", (False, True))
@TestMark.parametrize(
    ("Height", "BordersM", "Center"),
    (
        (
            12.25,
            (
                0.0012862500000000003,
                -0.013536250000000001,
                0.014148750000000002,
                -0.0006737500000000001,
            ),
            (4.764131938244365, 4.764131938244365, 6.125),
        ),
        (
            8.625,
            (
                0.0009056250000000004,
                -0.009530625000000003,
                0.009961875000000004,
                -0.0004743750000000002,
            ),
            (3.354337793253686, 3.354337793253686, 4.3125),
        ),
        (
            20.375,
            (
                0.0021393750000000007,
                -0.022514375000000003,
                0.023533125000000002,
                -0.001120625,
            ),
            (7.92401536667175, 7.92401536667175, 10.1875),
        ),
    ),
)
def TestHingePlane(
    Height: float,
    BordersM: tuple[float, float, float, float],
    Center: tuple[float, float, float],
    IncludeBrep: bool,
) -> None:
    Document = OpenHinge(Height, IncludeBrep)
    Original = Document.to_json()
    Angle = HalfTurn / 4.0
    Result = HingePlane(Document, Angle)
    AssertHingeView(Document, Result, Angle)
    assert Result.BordersMm == tuple(Length / 0.001 for Length in BordersM)
    Point = Result.CenterMm
    assert (Point.x, Point.y, Point.z) == NearValue(Center, abs=5e-14)
    assert Document.to_json() == Original


# complementary acute angles reveal swapped sine and cosine components hidden by a diagonal plane
@TestMark.parametrize("IncludeBrep", (False, True))
def TestHingeAngles(IncludeBrep: bool) -> None:
    Height = 15.0
    Document = OpenHinge(Height, IncludeBrep)
    for Angle in (HalfTurn / 10.0, 2.0 * HalfTurn / 5.0):
        Result = HingePlane(Document, Angle)
        AssertHingeView(Document, Result, Angle)
        assert Result.BordersMm == NearValue(
            (0.105 * Height, -1.105 * Height, 1.155 * Height, -0.055 * Height),
            abs=1e-14,
        )
        Point = Result.CenterMm
        Expected = (
            0.55 * Height * SinValue(Angle),
            0.55 * Height * Cosine(Angle),
            Height / 2.0,
        )
        assert (Point.x, Point.y, Point.z) == NearValue(Expected, abs=5e-14)
