from pytest import approx as Approx

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumValues import ParameterRole
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import ShellFeature
from interchange.geometry.Models.Selection import SelectPathElem
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import ShellCase


# the two identically named drivers must remain attached to the stock and the inward shell respectively
def CheckShellWall(Document: CadDocument, Request: ShellCase) -> None:
    (Solid,) = Document.bodies
    (Sketch,) = Document.sketches
    Steps = {Entry.id: Entry for Entry in Document.feature_timeline}
    Shell = Steps[Solid.final_feature_id]
    (BossId,) = Shell.input_feature_ids
    Stock = Steps[BossId]
    assert Stock.sketch_id == Sketch.id
    assert (Sketch.name, Stock.name, Shell.name) == Request.LabelsValue
    assert isinstance(Stock.definition, ExtrudeFeature)
    assert Stock.definition.length is not None
    assert Stock.definition.length.value == Approx(Request.DepthValue)
    assert isinstance(Shell.definition, ShellFeature)
    assert Shell.definition.outward is False
    assert Shell.definition.thickness.value == Approx(Request.WallValue)
    Depth, Thickness = Document.parameters
    for Driver, Owner, Length in (
        (Depth, Stock, Request.DepthValue),
        (Thickness, Shell, Request.WallValue),
    ):
        assert Driver.role == ParameterRole.KDriving and Driver.name == "D1"
        assert Driver.owner_id == Owner.id and Owner.parameter_ids == (Driver.id,)
        assert Driver.value.unit == "mm" and Driver.value.value == Approx(Length)
    (CapId,) = Shell.selection_ids
    (Choice,) = (
        PickValue for PickValue in Document.selections if PickValue.id == CapId
    )
    assert Choice.path == (SelectPathElem("feature", Stock.id, "face:1"),)
