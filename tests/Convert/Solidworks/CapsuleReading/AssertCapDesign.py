from pytest import approx as Approx

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from tests.Convert.Solidworks.CapsuleReading.AssertCapRing import AssertCapRing
from tests.Convert.Solidworks.OffsetSolids.AssertOffDrive import AssertOffDrive


# the single driving depth must remain owned by the forward boss consuming the selected principal sketch
def AssertCapDesign(Document: CadDocument, Source: CadDocument, Depth: float) -> None:
    assert Document.units == UnitSystem.KMillimeter
    (Profile,) = Document.sketches
    (Carrier,) = (
        Plane
        for Plane in Document.support_planes
        if Plane.id == Profile.support_plane_id
    )
    assert Carrier.name == Source.support_planes[0].name
    assert Carrier.transform == Source.support_planes[0].transform
    Scale = 1000.0 if Source.units == UnitSystem.KMeter else 1.0
    AssertCapRing(Profile, Source.sketches[0], Scale)
    Steps = {Entry.id: Entry for Entry in Document.feature_timeline}
    Owner = Steps[Document.bodies[0].final_feature_id]
    assert Owner.kind == FeatureKind.KExtrusion and Owner.operation == BooleanOp.KCreate
    (ParentId,) = Owner.input_feature_ids
    Parent = Steps[ParentId]
    assert Parent.order < Owner.order and not Parent.parameter_ids
    assert Profile.id == Parent.sketch_id == Owner.sketch_id
    Definition = Owner.definition
    assert isinstance(Definition, ExtrudeFeature) and not Definition.reversed
    assert Definition.end_condition == ExtrudeEnd.KBlind
    assert Definition.length is not None and Definition.length.unit == "mm"
    assert Definition.length.value == Approx(Depth, abs=1e-10)
    assert len(Document.parameters) == 1
    AssertOffDrive(Document, Owner, Depth)
