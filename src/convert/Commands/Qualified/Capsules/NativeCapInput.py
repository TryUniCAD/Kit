from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn, tau as FullTurn
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ProjectCapsule import (
    ProjectCapsule,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ReadCapArcs import (
    ReadCapArcs,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Preparation.Readback.ExactMm import ExactMm
from convert.Commands.Qualified.Capsules.CapInput import (
    KCapDepth,
    KCapPoints,
    KCapUnits,
)
from convert.Commands.Qualified.PartDesign import PartDesign
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector


# each baseline point is an independent semantic coordinate belonging to the two lines or the two arc centres
def ReadCapPoint(Value: object) -> tuple[float, float]:
    if not isinstance(Value, tuple) or len(CastValue(tuple[object, ...], Value)) != 2:
        raise ValueError("Missing original capsule coordinate pair")
    Width, Height = CastValue(tuple[object, object], Value)
    if type(Width) is not float or type(Height) is not float:
        raise ValueError("Invalid original capsule coordinate")
    return RequireScalar(Width), RequireScalar(Height)


# the exact displayed value must be considered before searching for another millimetre preimage
def SourceLength(Native: float, Units: UnitSystem) -> float:
    if Units == UnitSystem.KMeter:
        return Native
    Display = Native / 0.001
    if (Display * 0.001).hex() == Native.hex():
        return Display
    return ExactMm(Native, Display)


# the original joins and centres must retain their exact metre values for both regeneration and preview
def CapCoordinates(Values: object) -> tuple[tuple[float, float], ...]:
    if not isinstance(Values, tuple):
        raise ValueError("Missing original capsule points")
    Pairs = CastValue(tuple[object, ...], Values)
    if len(Pairs) != 6:
        raise ValueError("Invalid original capsule point count")
    return tuple(ReadCapPoint(Value) for Value in Pairs)


# regeneration recovers the authored metric unit and both tangent intervals without copying any stream data
def SourceProfile(Profile: Sketch, Values: object, Units: UnitSystem) -> Sketch:
    Points = CapCoordinates(Values)
    Radius, Start = ReadCapArcs(Points)
    Coordinates = tuple(
        (SourceLength(Along, Units), SourceLength(Across, Units))
        for Along, Across in Points
    )
    SizeValue = Radius if Units == UnitSystem.KMeter else Radius / 0.001
    return CapSketch(Profile, Coordinates, SizeValue, Start)


# the native and displayed profiles must preserve the same endpoint order and arc directions
def CapSketch(
    Profile: Sketch,
    Points: tuple[tuple[float, float], ...],
    SizeValue: float,
    Start: float,
) -> Sketch:
    First, Second, Third, Fourth, LeftCenter, RightCenter = tuple(
        PlaneVector(Along, Across) for Along, Across in Points
    )
    Lower, Right, Upper, LeftEnd = Profile.entities
    Edges = (
        ReplaceValue(Lower, geometry=LineGeometry(First, Second)),
        ReplaceValue(
            Right, geometry=ArcGeometry(RightCenter, SizeValue, Start, Start + HalfTurn)
        ),
        ReplaceValue(Upper, geometry=LineGeometry(Third, Fourth)),
        ReplaceValue(
            LeftEnd,
            geometry=ArcGeometry(
                LeftCenter, SizeValue, Start + HalfTurn, Start + FullTurn
            ),
        ),
    )
    return ReplaceValue(Profile, entities=Edges)


# verify every displayed join before checking tangent precision in the original metre frame
def CheckCapScale(Design: CadDocument, Values: object) -> None:
    Design.assert_valid()
    (Profile,) = Design.sketches
    Points = CapCoordinates(Values)
    Radius, Start = ReadCapArcs(Points)
    Display = tuple((Along / 0.001, Across / 0.001) for Along, Across in Points)
    if Design.units != UnitSystem.KMillimeter or Profile != CapSketch(
        Profile, Display, Radius / 0.001, Start
    ):
        raise ValueError("Capsule sketch differs from the original metre coordinates")
    Native = CapSketch(Profile, Points, Radius, Start)
    _ = ProjectCapsule(
        ReplaceValue(Design, units=UnitSystem.KMeter, sketches=(Native,))
    )


# the edited length remains public millimetres while the regenerated baseline uses the original metre driver
def NativeCapInput(Document: CadDocument, Locator: str) -> CadDocument:
    Design = PartDesign(Document, Locator)
    Length = Document.metadata.get(KCapDepth)
    Display = Document.metadata.get(KCapUnits)
    (Driver,) = Design.parameters
    (Creator,) = Design.feature_timeline
    (Profile,) = Design.sketches
    Definition = Creator.definition
    if (
        type(Length) is not float
        or RequireScalar(Length) <= 0
        or Length / 0.001 != Driver.value.value
        or type(Display) is not str
        or Display not in ("m", "mm")
        or type(Definition) is not ExtrudeFeature
    ):
        raise ValueError("Invalid original capsule units or depth")
    Units = UnitSystem(Display)
    Original = SourceProfile(Profile, Document.metadata.get(KCapPoints), Units)
    Distance = ReplaceValue(Driver.value, value=Length, unit="m")
    BossValue = ReplaceValue(
        Creator, definition=ReplaceValue(Definition, length=Distance)
    )
    return ReplaceValue(
        Design,
        parameters=(ReplaceValue(Driver, value=Distance),),
        feature_timeline=(BossValue,),
        sketches=(Original,),
        units=Units,
    )
