from dataclasses import replace as ReplaceValue
from math import atan2 as AngleFrom, pi as HalfTurn
from typing import Literal

from pytest import approx as Approx, mark as MarkTests

from convert.api.PreviewSlot import StraightSlot
from convert.api.SlotDocument import EditSlot, ReadSlotDesign, SlotDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.SlotDocuments.AssertSlotGraph import AssertSlotGraph


# equal initial outlines must retain which length stays fixed on a width edit across interchange and undo
@MarkTests.parametrize("Geometry", (False, True))
@MarkTests.parametrize(
    ("ModeName", "Length", "Spacing"),
    (("centers", 25.0, 25.0), ("overall", 35.0, 23.0)),
)
def TestSlotRound(
    Geometry: bool,
    ModeName: Literal["centers", "overall"],
    Length: float,
    Spacing: float,
) -> None:
    Design = StraightSlot(
        PlaneVector(-11.0, 7.0), 10.0, Length, ModeName, AngleFrom(4.0, 3.0), 6.0
    )
    Original = SlotDocument(Design, IncludeBrep=Geometry)
    Payload = Original.to_json(indent=None)
    Loaded = CadDocument.from_json(Payload)
    assert Loaded == Original and ReadSlotDesign(Loaded) == Design
    AssertSlotGraph(Loaded, Design, Geometry)
    Wider = ReplaceValue(Design, Width=12.0)
    Result = EditSlot(Loaded, Wider)
    AssertSlotGraph(Result, Wider, Geometry)
    Section = 12.0 * Spacing + 36.0 * HalfTurn
    assert Result.bodies[0].topology.volume == Approx(Section * 6.0)
    Turned = StraightSlot(
        PlaneVector(13, -2),
        8,
        46,
        "overall" if ModeName == "centers" else "centers",
        -HalfTurn / 2,
        17,
    )
    Edited = EditSlot(CadDocument.from_json(Result.to_json()), Turned)
    Saved = CadDocument.from_json(Edited.to_json())
    assert ReadSlotDesign(Saved) == Turned
    AssertSlotGraph(Saved, Turned, Geometry)
    assert Saved == SlotDocument(Turned, IncludeBrep=Geometry)
    assert EditSlot(Saved, Design).to_json(indent=None) == Payload
    assert Loaded.to_json(indent=None) == Payload
