from dataclasses import replace as ReplaceValue

from pytest import approx as Approx

from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadPreview
from tests.Convert.Solidworks.PocketReading.CheckPocketBody import CheckPocketBody
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import PocketCase


# the shared dimension name cannot distinguish either extrusion from a sketch owned radius or diameter
def AssertPocket(Original: CadDocument, Edited: CadDocument, Model: PocketCase) -> None:
    assert Edited.metadata[KPartSizes] == {
        Entry.id: Entry.value.value for Entry in Original.parameters
    }
    Stock, Cutter = Edited.feature_timeline
    assert Edited.bodies[0].final_feature_id == Cutter.id
    assert Cutter.input_feature_ids == (Stock.id,)
    for Owner, Driver, Depth in (
        (Stock, Edited.parameters[0], Model.StockDepth),
        (Cutter, Edited.parameters[-1], Model.BlindDepth),
    ):
        assert Driver.owner_id == Owner.id and Owner.parameter_ids == (Driver.id,)
        assert Driver.value.value == Approx(Depth, abs=1e-10)
        assert isinstance(Owner.definition, ExtrudeFeature)
        assert not Owner.definition.reversed and Owner.definition.length == Driver.value
    Outline, Profile = Edited.sketches
    assert Stock.sketch_id == Outline.id and Cutter.sketch_id == Profile.id
    (Entity,) = Profile.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry)
    assert (Curve.center.x, Curve.center.y, Curve.radius) == Approx(
        (*Model.Center, Model.Radius), abs=1e-10
    )
    if Model.RadialMode is None:
        assert (
            len(Edited.parameters) == 2
            and not Profile.constraints
            and not Profile.parameter_ids
        )
    else:
        Radial = Edited.parameters[1]
        assert Radial.owner_id == Profile.id and Profile.parameter_ids == (Radial.id,)
        (Relation,) = (
            Entry for Entry in Profile.constraints if Entry.parameter_id == Radial.id
        )
        assert Relation.kind == Model.RadialMode and Relation.driving
        Factor = 2 if Model.RadialMode == "diameter" else 1
        assert Radial.value.value == Approx(Model.Radius * Factor, abs=1e-10)
    Preview = ReadPreview(Edited)
    Solid = ReplaceValue(Edited, brep=Preview.Model, bodies=Preview.Bodies)
    CheckPocketBody(Solid, Model, Model.BlindDepth)
