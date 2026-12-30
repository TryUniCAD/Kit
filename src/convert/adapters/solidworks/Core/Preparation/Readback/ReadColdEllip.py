from dataclasses import replace as ReplaceValue
from itertools import product as MakePairs
from math import hypot as HypotValue, nextafter as NextFloat
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Preparation.Readback.FindColdMm import (
    FindColdMm,
)
from interchange.Core.Common import FreezeMapping
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector

# station rounding moves a unit axis component by only a few float steps
KAxisSteps = 12

# one stored station holds two planar coordinates in metres
KStation = tuple[float, float]


# nearby floats cover every axis component that can round to one stored station
def NearFloats(Center: float) -> tuple[float, ...]:
    Values = [Center]
    Lower = Upper = Center
    for _ in range(KAxisSteps):
        Lower, Upper = NextFloat(Lower, -float("inf")), NextFloat(Upper, float("inf"))
        Values += [Lower, Upper]
    return tuple(Values)


# one radius pair and unit axis must reproduce both stored stations without rounding drift
def FindEllipAxes(
    Center: KStation, Major: KStation, Minor: KStation
) -> tuple[PlaneVector, float, float]:
    MajorX, MajorY = Major[0] - Center[0], Major[1] - Center[1]
    RadiusA = HypotValue(MajorX, MajorY) * 1000
    RadiusB = HypotValue(Minor[0] - Center[0], Minor[1] - Center[1]) * 1000
    if min(RadiusA, RadiusB) <= 0:
        raise ValueError("SOLIDWORKS cold ellipse has no usable axis")
    for LongValue, ShortValue in MakePairs(
        dict.fromkeys((round(RadiusA, 9), RadiusA)),
        dict.fromkeys((round(RadiusB, 9), *NearFloats(RadiusB))),
    ):
        ScaleA, ScaleB = LongValue / 1000, ShortValue / 1000
        AxisX = next(
            (
                AxisValue
                for AxisValue in NearFloats(MajorX / ScaleA)
                if Center[0] + ScaleA * AxisValue == Major[0]
                and Center[1] + ScaleB * AxisValue == Minor[1]
            ),
            None,
        )
        AxisY = next(
            (
                AxisValue
                for AxisValue in NearFloats(MajorY / ScaleA)
                if Center[1] + ScaleA * AxisValue == Major[1]
                and Center[0] - ScaleB * AxisValue == Minor[0]
            ),
            None,
        )
        if AxisX is not None and AxisY is not None:
            return PlaneVector(AxisX, AxisY), LongValue, ShortValue
    raise ValueError("SOLIDWORKS cold ellipse has no exact unit axis source")


# each coordinate must match its own stored metre word before the next coordinate is read
def EllipCenterMm(Display: float, Native: float) -> float:

    # construction divides the centre by one thousand so only that inverse is exact
    return FindColdMm(Display, lambda LengthValue: LengthValue / 1000 == Native)


# the stored stations replace display rounded axes because construction emits those exact words
def ReadColdEllip(Original: Sketch) -> Sketch:
    PointsValue = Original.attributes.get("native_point_metres")
    if (
        Original.attributes.get("typed_curve") != "ellipse"
        or type(PointsValue) is not tuple
        or len(Original.entities) != 1
        or Original.constraints
    ):
        raise ValueError("SOLIDWORKS cold ellipse requires its typed stations")
    Stations = CastValue(tuple[KStation, ...], PointsValue)
    (Curve,) = Original.entities
    Geometry = Curve.geometry
    if len(Stations) != 6 or type(Geometry) is not EllipseGeometry:
        raise ValueError("SOLIDWORKS cold ellipse requires its typed stations")
    Center = Stations[0]

    CenterValue = PlaneVector(
        *(
            EllipCenterMm(Display, Native)
            for Display, Native in zip(
                (Geometry.center.x, Geometry.center.y), Center, strict=True
            )
        )
    )
    AxisValue, LongValue, ShortValue = FindEllipAxes(Center, Stations[2], Stations[3])
    return ReplaceValue(
        Original,
        entities=(
            ReplaceValue(
                Curve,
                geometry=ReplaceValue(
                    Geometry,
                    center=CenterValue,
                    major_axis=AxisValue,
                    major_radius=LongValue,
                    minor_radius=ShortValue,
                ),
                attributes=FreezeMapping(),
                provenance=None,
            ),
        ),
        attributes=FreezeMapping(),
        provenance=None,
    )
