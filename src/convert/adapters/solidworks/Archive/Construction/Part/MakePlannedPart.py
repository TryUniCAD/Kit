from convert.adapters.solidworks.Archive.Construction.Ellipse.EllipsePlan import (
    EllipsePlan,
)
from convert.adapters.solidworks.Archive.Construction.Ellipse.MakeEllipsePart import (
    MakeEllipsePart,
)
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Equations.MakeSizedPart import (
    MakeSizedPart,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeBlindPart import (
    MakeBlindPartFromPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeCirclePart import (
    MakeCirclePart,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KPartPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from interchange.document.Models.DocumentModel import CadDocument


# each proved plan type owns exactly one complete part composer
def MakePlannedPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput, PlanValue: KPartPlan
) -> PartCandidate:
    if isinstance(PlanValue, CirclePlan):
        return MakeCirclePart(DocumentValue, InputValue)
    if isinstance(PlanValue, EllipsePlan):
        return MakeEllipsePart(DocumentValue, InputValue)
    if isinstance(PlanValue, SizedPlan):
        return MakeSizedPart(DocumentValue, InputValue, PlanValue)
    return MakeBlindPartFromPlan(DocumentValue, InputValue, PlanValue)
