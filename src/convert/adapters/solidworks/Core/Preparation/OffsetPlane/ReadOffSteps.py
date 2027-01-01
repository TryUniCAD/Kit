from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import SelectPathElem
from interchange.geometry.Models.Sketch import Sketch


# removing the native profile step must preserve the actual dependency chain and the selected extrusion direction
def ReadOffSteps(
    DocumentValue: CadDocument, SketchValue: Sketch
) -> tuple[FeatureStep, FeatureStep, FeatureStep]:
    Steps = DocumentValue.feature_timeline
    (Datum,) = (Entry for Entry in Steps if type(Entry.definition) is RefPlaneFeature)
    (Profile,) = (
        Entry
        for Entry in Steps
        if Entry.kind == FeatureKind.KReference and Entry.sketch_id == SketchValue.id
    )
    (Creator,) = (Entry for Entry in Steps if type(Entry.definition) is ExtrudeFeature)
    (BodyValue,) = DocumentValue.bodies
    if (
        not Datum.order < Profile.order < Creator.order
        or Profile.input_feature_ids != (Datum.id,)
        or Profile.name != SketchValue.name
        or Profile.parameter_ids != SketchValue.parameter_ids
        or Profile.operation is not None
        or Profile.suppressed
        or Profile.configuration_states
        or Profile.selection_ids
        or Profile.OutputBodyIds
        or Creator.input_feature_ids != (Profile.id,)
        or Creator.sketch_id != SketchValue.id
        or Creator.operation != BooleanOp.KCreate
        or Creator.selection_ids
        or BodyValue.final_feature_id != Creator.id
    ):
        raise ValueError("SOLIDWORKS offset readback lacks its ordered feature owners")
    (Direction,) = DocumentValue.selections
    SketchId = SketchValue.attributes.get("native_object_id")
    CreatorId = Creator.attributes.get("native_object_id")
    if (
        type(SketchId) is not int
        or type(CreatorId) is not int
        or Profile.attributes.get("native_object_id") != SketchId
        or Direction.path != (SelectPathElem("sketch", SketchValue.id, "N_Axis"),)
        or Direction.query.get("topology_role") != "direction_axis"
        or Direction.query.get("native_owner_id") != CreatorId
        or Direction.query.get("native_target_id") != SketchId
        or Direction.point is not None
    ):
        raise ValueError("SOLIDWORKS offset boss lacks its own sketch normal")
    return Datum, Profile, Creator
