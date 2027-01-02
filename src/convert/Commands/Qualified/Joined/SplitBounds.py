from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from math import isfinite as IsFinite
from typing import cast as CastValue

from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector


# an editable length must survive numeric conversion without coercing flags or rounding integer coordinates
def JoinScalar(Value: object) -> float:
    if type(Value) not in (int, float):
        raise ValueError("joined sizes require plain numbers")
    try:
        Number = float(CastValue(float, Value))
    except OverflowError as Error:
        raise ValueError("joined size exceeds the numeric range") from Error
    if not IsFinite(Number) or Number != Value:
        raise ValueError("joined sizes require finite representable numbers")
    return Number


# local sketch and driver labels cannot identify distinct owners across both features
def CheckJoinKeys(Inputs: Mapping[str, object], Allowed: set[str]) -> None:
    if not isinstance(CastValue(object, Inputs), Mapping) or any(
        type(Owner) is not str or Owner not in Allowed for Owner in Inputs
    ):
        raise ValueError("joined size keys must be exact owner identities")


# sharing all four corners preserves the directed loop and the existing axis relation on every edge
def SplitBounds(Profile: Sketch, Bounds: tuple[float, ...]) -> Sketch:
    if type(CastValue(object, Bounds)) is not tuple or len(Bounds) != 4:
        raise ValueError(
            "joined sketch bounds require a tuple of four millimetre coordinates"
        )
    LeftEdge, Bottom, Right, Upper = (JoinScalar(Value) for Value in Bounds)
    Corners = (
        PlaneVector(LeftEdge, Bottom),
        PlaneVector(Right, Bottom),
        PlaneVector(Right, Upper),
        PlaneVector(LeftEdge, Upper),
    )
    Edges = tuple(
        ReplaceValue(Entity, geometry=LineGeometry(Start, Finish))
        for Entity, Start, Finish in zip(
            Profile.entities, Corners, (*Corners[1:], Corners[0]), strict=True
        )
    )
    return ReplaceValue(Profile, entities=Edges)
