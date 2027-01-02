from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import SelectPathElem
from interchange.geometry.Models.Sketch import Sketch


# the single neutral extrusion must consume the same profile and normal as the resolved dependency chain
def ReadCapStep(Document: CadDocument, Profile: Sketch) -> FeatureStep:
    Steps = Document.feature_timeline
    (Creator,) = (Entry for Entry in Steps if type(Entry.definition) is ExtrudeFeature)
    (ParentId,) = Creator.input_feature_ids
    (Parent,) = (Entry for Entry in Steps if Entry.id == ParentId)
    (DatumId,) = Parent.input_feature_ids
    (Datum,) = (Entry for Entry in Steps if Entry.id == DatumId)
    (Carrier,) = (
        Plane
        for Plane in Document.support_planes
        if Plane.id == Profile.support_plane_id
    )
    PlaneId = Carrier.attributes.get("native_object_id")
    SketchId = Profile.attributes.get("native_object_id")
    if (
        not Datum.order < Parent.order < Creator.order
        or type(PlaneId) is not int
        or Carrier.attributes.get("principal") is not True
        or Datum.attributes.get("native_object_id") != PlaneId
        or Profile.attributes.get("support_plane_native_id") != PlaneId
        or type(SketchId) is not int
        or Parent.attributes.get("native_object_id") != SketchId
        or Parent.kind != FeatureKind.KReference
        or Parent.name != Profile.name
        or Parent.sketch_id != Profile.id
        or Parent.operation is not None
        or Parent.suppressed
        or Parent.configuration_states
        or Parent.parameter_ids
        or Parent.selection_ids
        or Parent.OutputBodyIds
        or Creator.sketch_id != Profile.id
    ):
        raise ValueError(
            "SOLIDWORKS capsule lacks its ordered support and sketch owners"
        )
    (Direction,) = Document.selections
    CreatorId = Creator.attributes.get("native_object_id")
    if (
        type(CreatorId) is not int
        or Direction.path != (SelectPathElem("sketch", Profile.id, "N_Axis"),)
        or Direction.query.get("topology_role") != "direction_axis"
        or Direction.query.get("native_owner_id") != CreatorId
        or Direction.query.get("native_target_id") != SketchId
        or Direction.point is not None
    ):
        raise ValueError("SOLIDWORKS capsule requires its own sketch normal")
    return Creator
