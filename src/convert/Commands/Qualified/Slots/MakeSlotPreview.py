from itertools import combinations as PointPairs
from math import dist as Distance, isfinite as IsFinite, pi as HalfTurn

from convert.Commands.Qualified.Slots.BuildSlotSketch import BuildSlotSketch
from convert.Commands.Qualified.Slots.ReadSlotNum import ReadSlotNum
from convert.Commands.Qualified.Slots.SlotPoints import SlotPoints
from convert.Commands.Qualified.Slots.SlotPreview import SlotPreview
from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot
from convert.Geometry.Extrude.Trimmed.TrimOperand import ReadOperand
from convert.Geometry.Extrude.Trimmed.TrimOrder import JoinTolerance, MatchTrimEnds
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CheckCapsule import (
    CheckCapsule,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleBody import (
    CapsuleBody,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleRim import (
    CapsuleRim,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector


# external callers can supply arbitrary values despite the two static length choices
def CheckLengthMode(ModeValue: object) -> None:
    if type(ModeValue) is not str or ModeValue not in (
        "centers",
        "overall",
    ):
        raise ValueError("Slot length must specify centers or overall")


# the declared length mode selects the independent driver before any arc centres are placed
def SlotLengths(Design: StraightSlot, Width: float) -> tuple[float, float]:
    Length = ReadSlotNum(Design.Length, "slot length", 0.0)
    CheckLengthMode(Design.LengthMode)
    if Design.LengthMode == "centers":
        Spacing, Overall = Length, Length + Width
    else:
        Spacing, Overall = Length - Width, Length
    if Spacing <= 0.0 or not IsFinite(Overall) or Overall <= max(Spacing, Width):
        raise ValueError(
            "The overall length must exceed the slot width and center spacing"
        )
    return Spacing, Overall


# solid construction requires representable tangent joins and a distinct top face at the requested depth
def MakeSlotPreview(Design: StraightSlot) -> SlotPreview:
    Width = ReadSlotNum(Design.Width, "slot width", 0.0)
    Depth = ReadSlotNum(Design.Depth, "slot depth", 0.0)
    Heading = ReadSlotNum(Design.Heading, "slot heading")
    if abs(Heading) > HalfTurn:
        raise ValueError("Slot heading must be between minus pi and pi radians")
    Spacing, Overall = SlotLengths(Design, Width)
    Radius = Width / 2
    Start = Heading - HalfTurn / 2
    Points = SlotPoints(Design.StartCenter, Spacing, Heading, Radius)
    RimValues = CapsuleRim(Points, Radius, Start)
    Right, LeftArc = RimValues[1].Geometry, RimValues[3].Geometry
    if not isinstance(Right, ArcGeometry) or not isinstance(LeftArc, ArcGeometry):
        raise ValueError("A straight slot requires two arc caps")
    if min(Radius, Spacing, Depth) <= JoinTolerance(RimValues):
        raise ValueError("The slot is too small to resolve distinct edges")
    CheckCapsule(Points, Right, LeftArc, 1.0)
    Curves = tuple(
        ReadOperand(Entry.Geometry, StableAngles=True) for Entry in RimValues
    )
    Endpoints = tuple(
        Point for Curve in Curves for Point in (Curve.Start, Curve.Finish)
    )
    Matches = MatchTrimEnds(Endpoints, JoinTolerance(Curves))
    if Matches != (7, 2, 1, 4, 3, 6, 5, 0):
        raise ValueError("Slot sides and arcs must close in perimeter order")
    Model, Topology, Centroid = CapsuleBody(
        "slot/body", Transform(), Points, Depth, Radius, Start, PlanarSlot=True
    )
    Tolerance = max(EdgeValue.tolerance for EdgeValue in Model.edges)
    if min(Radius, Spacing, Depth) <= Tolerance or any(
        Distance(First, Second) <= Tolerance for First, Second in PointPairs(Points, 2)
    ):
        raise ValueError("Slot joins must remain distinct at the solid edge tolerance")
    return SlotPreview(
        Design,
        BuildSlotSketch(Points, Radius, Start),
        Model,
        Topology,
        Centroid,
        Spacing,
        Overall,
        Radius,
        PlaneVector(*Points[5]),
    )
