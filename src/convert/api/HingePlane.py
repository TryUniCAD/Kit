from convert.Commands.Qualified.Joined.HingePlane import (
    CheckHingeAngle,
    HingeView as HingeView,
    ProjectHinge,
)
from interchange.document.Models.DocumentModel import CadDocument


# reject unsupported rotations before reconstructing the axis from the retained document
def HingePlane(Document: CadDocument, AngleRad: float) -> HingeView:
    return ProjectHinge(Document, CheckHingeAngle(AngleRad))
