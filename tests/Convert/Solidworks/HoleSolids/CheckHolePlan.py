from convert.api.PreviewHole import SimpleHoleSpec
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureKinds import HoleFeature
from interchange.geometry.Models.Selection import SelectPathElem
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import ParameterValue
from tests.Convert.Solidworks.HoleSolids.CheckHoleSketch import CheckHoleSketch


# the placement point must belong to the end of the actual seed feature selected for removal
def CheckHolePlan(Document: CadDocument, Sizes: SimpleHoleSpec) -> None:
    assert Document.validate() == () and Document.source.format_id == "kit-neutral"
    assert Document.units == UnitSystem.KMillimeter and not Document.brep_payloads
    assert (
        "solidworks_source_bytes" not in Document.metadata
        and '"$bytes"' not in Document.to_json()
    )
    Stock, Cutter = Document.feature_timeline
    Outline, Profile = Document.sketches
    (Result,) = Document.bodies
    assert Stock.kind == FeatureKind.KExtrusion and Stock.operation == BooleanOp.KCreate
    assert (
        Cutter.kind == FeatureKind.KHole and Cutter.operation == BooleanOp.KCutOperation
    )
    assert Stock.order < Cutter.order and Cutter.input_feature_ids == (Stock.id,)
    assert Stock.sketch_id == Outline.id and Cutter.sketch_id == Profile.id
    assert Result.final_feature_id == Cutter.id
    Support, Scope = Document.selections
    assert Cutter.selection_ids == (Support.id, Scope.id)
    assert Support.path == (SelectPathElem("feature", Stock.id, "end_face"),)
    assert Support.point == SpaceVector(Sizes.CenterX, Sizes.CenterY, Sizes.Thickness)
    assert Scope.path == (SelectPathElem("feature", Stock.id, "body"),)
    assert Cutter.attributes["direction"] == (0.0, 0.0, -1.0)
    Planes = {Datum.id: Datum for Datum in Document.support_planes}
    assert Planes[Outline.support_plane_id].transform == Transform()
    Upper = Planes[Profile.support_plane_id]
    assert Upper.support_selection_id == Support.id
    assert Upper.transform == Transform(SpaceVector(0.0, 0.0, Sizes.Thickness))
    CheckHoleSketch(Document, Sizes)
    CheckHoleDrives(Document, Sizes)


# a through cut must keep its semantic end condition without introducing a second driver for stock thickness
def CheckHoleDrives(Document: CadDocument, Sizes: SimpleHoleSpec) -> None:
    Stock, Cutter = Document.feature_timeline
    Expected = {
        "Width": Sizes.Width,
        "Height": Sizes.Height,
        "Thickness": Sizes.Thickness,
        "CenterX": Sizes.CenterX,
        "CenterY": Sizes.CenterY,
        "Diameter": Sizes.Diameter,
    }
    if Sizes.BlindDepth is not None:
        Expected["BlindDepth"] = Sizes.BlindDepth
    Drivers = {Driver.name: Driver for Driver in Document.parameters}
    assert len(Drivers) == len(Document.parameters) and set(Drivers) == set(Expected)
    for Label, Length in Expected.items():
        Driver = Drivers[Label]
        assert Driver.role == ParameterRole.KDriving and Driver.expression is None
        assert Driver.value == ParameterValue(Length, ValueKind.KLength, "mm")
    Height = Drivers["Thickness"]
    assert Height.owner_id == Stock.id and Stock.parameter_ids == (Height.id,)
    assert Stock.definition == ExtrudeFeature(Height.value)
    Definition = Cutter.definition
    assert isinstance(Definition, HoleFeature)
    assert Cutter.attributes["diameter_parameter_id"] == Drivers["Diameter"].id
    assert Definition.diameter == Drivers["Diameter"].value
    if Sizes.BlindDepth is None:
        assert (
            not Cutter.parameter_ids
            and Definition.end_condition == ExtrudeEnd.KThroughAll
        )
        assert Definition.depth == ParameterValue(0.0, ValueKind.KLength, "mm")
    else:
        Blind = Drivers["BlindDepth"]
        assert Blind.owner_id == Cutter.id and Cutter.parameter_ids == (Blind.id,)
        assert (
            Definition.end_condition == ExtrudeEnd.KBlind
            and Definition.depth == Blind.value
        )
