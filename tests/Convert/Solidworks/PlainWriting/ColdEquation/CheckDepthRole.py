from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Capability
from interchange.Enums.EnumValues import ParameterRole
from interchange.Records.RecordParameter import Expression


# a role change updates the expression owner and capability while leaving the common measured length unchanged
def CheckDepthRole(Changed: CadDocument, Linked: bool) -> None:
    assert (Capability.KExpressions in Changed.capabilities) is Linked
    (Sketch,) = Changed.sketches
    (DepthId,) = Changed.feature_timeline[0].parameter_ids
    (Depth,) = (Driver for Driver in Changed.parameters if Driver.id == DepthId)
    assert Depth.value.value == 19.5625
    if not Linked:
        assert Depth.role == ParameterRole.KDriving and Depth.expression is None
    else:
        assert Depth.role == ParameterRole.KDerived
        assert Depth.expression == Expression(
            f'"D1@{Sketch.name}" / 2', (Sketch.parameter_ids[0],), "solidworks"
        )
