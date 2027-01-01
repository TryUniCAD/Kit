from math import sin as SineValue

from convert.Geometry.Revolve.SweepFrame import RotateRadial
from convert.Geometry.Revolve.SweepVector import CrossVector, OffsetVector
from interchange.brep.Topology.BrepMath import IsFiniteSpace
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# the angular bisector needs the volume weighted radius even for a very thin annular sector
def SectorCenter(
    Meridian: tuple[tuple[float, float], ...],
    Origin: SpaceVector,
    Direction: SpaceVector,
    Radial: SpaceVector,
    Angle: float,
) -> SpaceVector:
    Radii = {Point[0] for Point in Meridian}
    Heights = {Point[1] for Point in Meridian}
    if len(Radii) != 2 or len(Heights) != 2 or min(Radii) <= 0.0:
        raise ValueError(
            "Principal revolution requires an off-axis rectangular profile"
        )
    Inner, Outer = sorted(Radii)
    Lower, Upper = sorted(Heights)
    MeanRadius = (2.0 / 3.0) * (Outer + Inner * (Inner / (Outer + Inner)))
    HalfAngle = Angle * 0.5
    Frame = Transform(Origin, Radial, CrossVector(Direction, Radial), Direction)
    Midpoint = OffsetVector(Origin, Direction, Lower * 0.5 + Upper * 0.5)
    Center = OffsetVector(
        Midpoint,
        RotateRadial(Frame, HalfAngle),
        MeanRadius * (SineValue(HalfAngle) / HalfAngle),
    )
    if not IsFiniteSpace(Center):
        raise ValueError("Principal revolution center exceeds finite geometry")
    return Center
