from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)


# a tangent tool must be rejected both before and after rounding the sketch coordinates to metres
def CheckPocketWall(
    Vertices: tuple[tuple[float, float], ...], Circle: CircleInput
) -> None:
    CenterX, CenterY = Circle.CenterValue
    Radius = Circle.RadiusValue
    XValues, YValues = zip(*Vertices, strict=True)
    if not min(XValues) < CenterX - Radius < CenterX + Radius < max(XValues) or not min(
        YValues
    ) < CenterY - Radius < CenterY + Radius < max(YValues):
        raise ValueError("blind pocket must lie strictly inside the stock")
