from pytest import approx as Approx

from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.OffsetSolids.AssertOffDatum import AssertOffDatum
from tests.Convert.Solidworks.OffsetSolids.AssertOffDrive import AssertOffDrive


# the terminal boss must consume the offset sketch and retain separate radius and depth controls
def AssertOffDesign(
    Document: CadDocument,
    Source: CadDocument,
    Signed: float,
    Radius: float,
    Depth: float,
) -> None:
    Steps = {Entry.id: Entry for Entry in Document.feature_timeline}
    (Sketch,) = Document.sketches
    (Owner,) = (
        Entry for Entry in Steps.values() if Entry.kind == FeatureKind.KExtrusion
    )
    assert Owner.operation == BooleanOp.KCreate
    assert Owner.id == Document.bodies[0].final_feature_id
    (ParentId,) = Owner.input_feature_ids
    Profile = Steps[ParentId]
    (DatumId,) = Profile.input_feature_ids
    Datum = Steps[DatumId]
    assert Datum.order < Profile.order < Owner.order
    assert Sketch.id == Profile.sketch_id == Owner.sketch_id
    assert Sketch.parameter_ids == Profile.parameter_ids
    AssertOffDatum(Document, Source, Datum, Signed)
    (Entity,) = Sketch.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry) and not Entity.construction
    assert (Curve.center.x, Curve.center.y) == (0, 0)
    assert Curve.radius == Approx(Radius, abs=1e-10)
    Definition = Owner.definition
    assert (
        isinstance(Definition, ExtrudeFeature)
        and Definition.end_condition == ExtrudeEnd.KBlind
    )
    assert Definition.length is not None and Definition.length.unit == "mm"
    assert Definition.length.value == Approx(Depth, abs=1e-10)
    assert len(Document.parameters) == 3
    AssertOffDrive(Document, Datum, abs(Signed))
    AssertOffDrive(Document, Profile, Radius)
    AssertOffDrive(Document, Owner, Depth)
