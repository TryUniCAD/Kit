from math import pi as PiValue
from sys import float_info as FloatInfo

from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# canonical sweep compilation may use only explicit valid model geometry and part identity
def CheckSweepInput(
    SectionValue: CircleGeometry,
    PathValue: ArcGeometry,
    DensityValue: float,
) -> None:
    if type(SectionValue) is not CircleGeometry or type(PathValue) is not ArcGeometry:
        raise ValueError("sweep requires one exact circle and one exact arc")
    if not all(
        type(Value) in (int, float)
        for Value in (SectionValue.Radius, PathValue.Radius, DensityValue)
    ) or not (
        0.001 <= SectionValue.Radius < PathValue.Radius <= 0.15
        and 0 < DensityValue <= FloatInfo.max
    ):
        raise ValueError(
            "sweep requires separated measured radii and positive finite density"
        )
    if (
        SectionValue.Center != PlaneVector(0.0, 0.0)
        or PathValue.Center != PlaneVector(0.0, PathValue.Radius)
        or type(PathValue.StartAngle) not in (int, float)
        or type(PathValue.EndAngle) not in (int, float)
        or (PathValue.StartAngle, PathValue.EndAngle) != (-PiValue / 2, 0.0)
    ):
        raise ValueError(
            "sweep requires an origin centred right section and positive origin start front quarter arc"
        )
