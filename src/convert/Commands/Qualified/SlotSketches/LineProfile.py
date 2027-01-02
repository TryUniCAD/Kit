from dataclasses import replace as ReplaceValue
from itertools import combinations as PointPairs
from math import dist as Distance, pi as HalfTurn

from convert.Commands.Qualified.Slots.BuildSlotSketch import BuildSlotSketch
from convert.Commands.Qualified.Slots.SlotPoints import SlotPoints
from convert.Commands.Qualified.SlotSketches.LinePlacement import LinePlacement
from convert.Commands.Qualified.SlotSketches.SlotDesigns import LineSlot
from convert.Geometry.Extrude.Trimmed.TrimOrder import JoinTolerance
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CheckCapsule import (
    CheckCapsule,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleRim import (
    CapsuleRim,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.Sketch import Sketch


# the standalone sketch needs a single construction axis and four distinct tangent joins after placement
def LineProfile(Design: LineSlot) -> Sketch:
    Origin, Spacing, Heading, Radius = LinePlacement(Design)
    Start = Heading - HalfTurn / 2
    Points = SlotPoints(Origin, Spacing, Heading, Radius)
    RimValues = CapsuleRim(Points, Radius, Start)
    Tolerance = JoinTolerance(RimValues)
    if min(Radius, Spacing) <= Tolerance or any(
        Distance(First, Second) <= Tolerance for First, Second in PointPairs(Points, 2)
    ):
        raise ValueError("Slot joins and centres must remain distinct after placement")
    Right, LeftArc = RimValues[1].Geometry, RimValues[3].Geometry
    if not isinstance(Right, ArcGeometry) or not isinstance(LeftArc, ArcGeometry):
        raise ValueError("A straight slot requires two arc caps")
    CheckCapsule(Points, Right, LeftArc, 1.0)
    Profile = BuildSlotSketch(Points, Radius, Start)
    Entities = tuple(Entry for Entry in Profile.entities if Entry.id != "slot/middle")
    return ReplaceValue(Profile, entities=Entities)
