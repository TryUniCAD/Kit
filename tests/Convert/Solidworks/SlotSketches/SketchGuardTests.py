from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn

from pytest import raises as RaisesError

from convert.api.SketchSlot import EditSketchSlot, ReadSketchSlot, SketchSlot
from convert.Commands.Qualified.SlotSketches.SlotDesigns import CenterArcSlot
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector


# injected state must survive generic interchange without becoming permission to replace it on a slot edit
def TestSketchGuard() -> None:
    Design = CenterArcSlot(PlaneVector(-3.0, 7.0), 20.0, 0.0, HalfTurn / 2, 6.0)
    Document = CadDocument.from_json(SketchSlot(Design).to_json())
    Change = ReplaceValue(Design, Radius=25.0)
    Other = SketchSlot(Change)
    (Profile,) = Document.sketches
    WrongArea = {**Profile.attributes, "slot.area_mm2": 1.0}
    WrongLength = {**Profile.attributes, "slot.perimeter_mm": 1.0}
    for Candidate in (
        ReplaceValue(Document, parameters=Other.parameters, source=Other.source),
        ReplaceValue(Document, sketches=Other.sketches),
        ReplaceValue(Document, sketches=(ReplaceValue(Profile, attributes=WrongArea),)),
        ReplaceValue(
            Document, sketches=(ReplaceValue(Profile, attributes=WrongLength),)
        ),
        ReplaceValue(Document, metadata={**Document.metadata, "extra": "foreign"}),
    ):
        with RaisesError(ValueError):
            _ = ReadSketchSlot(Candidate)
        with RaisesError(ValueError):
            _ = EditSketchSlot(Candidate, Change)
    assert ReadSketchSlot(Document) == Design
