from dataclasses import replace as ReplaceValue

from pytest import mark as MarkTests, raises as RaisesError

from convert.api.PreviewSlot import StraightSlot
from convert.api.SlotDocument import EditSlot, ReadSlotDesign, SlotDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc


# replacing the design must never silently discard stale geometry or foreign content from the source
@MarkTests.parametrize("Geometry", (False, True))
def TestSlotGuard(Geometry: bool) -> None:
    Design = StraightSlot(PlaneVector(4.0, -6.0), 8.0, 27.0, "centers", 0.0, 3.0)
    Source = SlotDocument(Design, IncludeBrep=Geometry)
    Document = CadDocument.from_json(Source.to_json())
    Wider = ReplaceValue(Design, Width=12.0)
    Other = SlotDocument(Wider, IncludeBrep=Geometry)
    Foreign = MakeCapsuleDoc("Front", UnitsValue=UnitSystem.KMillimeter)
    Foreign.assert_valid()
    (Profile,) = Document.sketches
    (Owner,) = Document.feature_timeline
    (Solid,) = Document.bodies
    Broken: tuple[CadDocument, ...] = (
        Foreign,
        ReplaceValue(Document, parameters=Other.parameters, source=Other.source),
        ReplaceValue(Document, sketches=Other.sketches),
        ReplaceValue(Document, bodies=Other.bodies),
        ReplaceValue(Document, bodies=(ReplaceValue(Solid, attributes={}),)),
        ReplaceValue(Document, source=Other.source),
        ReplaceValue(
            Document, feature_timeline=(ReplaceValue(Owner, suppressed=True),)
        ),
        ReplaceValue(Document, sketches=(ReplaceValue(Profile, parameter_ids=()),)),
        ReplaceValue(Document, metadata={**Document.metadata, "extra": "foreign"}),
        ReplaceValue(Document, units=UnitSystem.KMeter),
    )
    if Geometry:
        Broken = Broken + (ReplaceValue(Document, brep=Other.brep),)
    for Candidate in Broken:
        with RaisesError(ValueError):
            _ = ReadSlotDesign(Candidate)
        with RaisesError(ValueError):
            _ = EditSlot(Candidate, Wider)
    with RaisesError(ValueError):
        _ = EditSlot(Document, ReplaceValue(Design, Depth=0.0))
    assert Document == Source
