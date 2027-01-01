from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KPartPlan,
)
from convert.adapters.solidworks.Core.Preparation.Circle.IsCirclePart import (
    IsCirclePart,
)
from convert.adapters.solidworks.Core.Preparation.Circle.PlanCircle import (
    PlanCircle,
)
from convert.adapters.solidworks.Core.Preparation.Ellipse.IsEllipsePart import (
    IsEllipsePart,
)
from convert.adapters.solidworks.Core.Preparation.Ellipse.PlanEllipse import (
    PlanEllipse,
)
from convert.adapters.solidworks.Core.Preparation.Equations.IsSizedPart import (
    IsSizedPart,
)
from convert.adapters.solidworks.Core.Preparation.Equations.PlanSizedPart import (
    PlanSizedPart,
)
from convert.adapters.solidworks.Core.Preparation.PlanPartWrite import (
    PlanPartWrite,
)
from interchange.document.Models.DocumentModel import CadDocument


# selection and preparation must agree on one planner for each authored part profile
def PlanNative(DocumentValue: CadDocument) -> KPartPlan:
    if IsSizedPart(DocumentValue):
        return PlanSizedPart(DocumentValue)
    if IsCirclePart(DocumentValue):
        return PlanCircle(DocumentValue)
    if IsEllipsePart(DocumentValue):
        return PlanEllipse(DocumentValue)
    return PlanPartWrite(DocumentValue)
