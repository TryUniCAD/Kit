from dataclasses import dataclass as DataClass
from hashlib import sha256 as HashBytes
from json import dumps as JsonText
from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.Records.RecordSource import CadSource


# an omitted cutting distance has through semantics and must remain distinct from a blind cut at the stock thickness
@DataClass(frozen=True, slots=True)
class SimpleHoleSpec:
    Width: float
    Height: float
    Thickness: float
    CenterX: float
    CenterY: float
    Diameter: float
    BlindDepth: float | None


# design and solid views must reject the same invalid or unrepresentable material boundaries
def CheckSimpleHole(Sizes: SimpleHoleSpec) -> SimpleHoleSpec:
    try:
        Width = RequireScalar(Sizes.Width)
        Height = RequireScalar(Sizes.Height)
        Thickness = RequireScalar(Sizes.Thickness)
        CenterX = RequireScalar(Sizes.CenterX)
        CenterY = RequireScalar(Sizes.CenterY)
        Diameter = RequireScalar(Sizes.Diameter)
        Depth = None if Sizes.BlindDepth is None else RequireScalar(Sizes.BlindDepth)
    except (TypeError, OverflowError) as Error:
        raise ValueError("simple hole dimensions must be finite numbers") from Error
    Radius = Diameter / 2.0
    if (
        not 0.0 < CenterX - Radius < CenterX < CenterX + Radius < Width
        or not 0.0 < CenterY - Radius < CenterY < CenterY + Radius < Height
        or Thickness <= 0.0
        or not IsFinite(Width * Height * Thickness)
        or (Depth is not None and not 0.0 < Thickness - Depth < Thickness)
    ):
        raise ValueError(
            "simple hole requires an interior circle and a positive stock or blind floor"
        )
    return SimpleHoleSpec(Width, Height, Thickness, CenterX, CenterY, Diameter, Depth)


# hashing the explicit design gives both projections one identity independent of native files and saved record numbers
def HoleSource(Sizes: SimpleHoleSpec) -> CadSource:
    Design = (
        "upper-face-simple-hole-mm",
        Sizes.Width,
        Sizes.Height,
        Sizes.Thickness,
        Sizes.CenterX,
        Sizes.CenterY,
        Sizes.Diameter,
        Sizes.BlindDepth,
    )
    Payload = JsonText(Design, separators=(",", ":"), allow_nan=False).encode("ascii")
    return CadSource(
        "kit-neutral", "<simple hole design>", HashBytes(Payload).hexdigest()
    )
