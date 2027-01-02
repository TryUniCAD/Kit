from convert.api.EditBossProfile import EditBossProfile
from convert.api.EditPartSizes import EditPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# the profile and depth edits must reach separate owners even when both drivers are named alike
def ChangeProfile(Model: CadDocument, Expected: CadDocument) -> CadDocument:
    (Sketch,) = Expected.sketches
    (Entity,) = Sketch.entities
    Shape = Entity.geometry
    if type(Shape) is CircleGeometry:
        (Radial,) = (
            Relation for Relation in Sketch.constraints if Relation.parameter_id
        )
        Edited = EditBossProfile(Model, Shape, Diameter=Radial.kind == "diameter")
    else:
        assert type(Shape) is EllipseGeometry
        Edited = EditBossProfile(Model, Shape)
    assert Edited.feature_timeline == Model.feature_timeline
    assert Edited.sketches == Expected.sketches
    (DepthId,) = Model.feature_timeline[0].parameter_ids
    (Depth,) = (
        Driver.value.value for Driver in Expected.parameters if Driver.id == DepthId
    )
    assert type(Depth) is float
    Changed = EditPartSizes(Edited, {DepthId: Depth})
    assert Changed.parameters == Expected.parameters
    assert Changed.feature_timeline == Expected.feature_timeline
    return Changed
