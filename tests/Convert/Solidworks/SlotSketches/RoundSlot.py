from convert.api.SketchSlot import EditSketchSlot, ReadSketchSlot, SketchSlot
from convert.Commands.Qualified.SlotSketches.SlotDesigns import KSlotDesign
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.Transform import Transform


# a saved profile must keep the original controls after an independent edit and exact reversal
def RoundSlot(Design: KSlotDesign, Change: KSlotDesign) -> tuple[Sketch, Sketch]:
    Source = SketchSlot(Design)
    Payload = Source.to_json(indent=None)
    Loaded = CadDocument.from_json(Payload)
    assert Loaded == Source and ReadSketchSlot(Loaded) == Design
    Edited = EditSketchSlot(Loaded, Change)
    Saved = CadDocument.from_json(Edited.to_json())
    assert Saved == SketchSlot(Change) and ReadSketchSlot(Saved) == Change
    for Document in (Loaded, Saved):
        Document.assert_valid()
        assert Document.units == UnitSystem.KMillimeter
        assert (
            not Document.bodies and Document.brep is None and not Document.brep_payloads
        )
        (Plane,) = Document.support_planes
        (Profile,) = Document.sketches
        assert Profile.support_plane_id == Plane.id == "slot/plane"
        assert Plane.transform == Transform() and not Profile.suppressed
        assert Profile.parameter_ids and Profile.parameter_ids == tuple(
            Entry.id for Entry in Document.parameters
        )
        Construction, *Boundary = Profile.entities
        assert Construction.construction and Construction.id == "slot/axis"
        assert len(Boundary) == 4 and not any(Entry.construction for Entry in Boundary)
        assert Profile.closed_profile_entity_ids == (
            tuple(Entry.id for Entry in Boundary),
        )
    assert EditSketchSlot(Saved, Design).to_json(indent=None) == Payload
    assert Loaded.to_json(indent=None) == Payload
    return Loaded.sketches[0], Saved.sketches[0]
