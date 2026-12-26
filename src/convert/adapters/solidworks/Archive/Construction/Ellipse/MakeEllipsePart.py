from convert.adapters.solidworks.Archive.Construction.Ellipse.MakeEllipProf import (
    MakeEllipProf,
)
from convert.adapters.solidworks.Archive.Construction.Ellipse.ProjectEllipse import (
    ProjectEllipse,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.FinishBlindMut import (
    FinishBlindMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from interchange.document.Models.DocumentModel import CadDocument


# the full ellipse keeps the ordinary allocation while its manager announces the empty body map
def MakeEllipsePart(
    DocumentValue: CadDocument, InputValue: PartBuildInput
) -> PartCandidate:
    PlanValue = ProjectEllipse(DocumentValue)
    CheckPartInput(DocumentValue, InputValue, PlanValue)
    Allocator = PersistentIds()
    SystemValue = MakePartBaseMut(InputValue, PlanValue, Allocator)
    ProfileValue = MakeEllipProf(
        SystemValue, PlanValue, InputValue.TargetValue, Allocator
    )
    SystemValue.ManagerValue.FieldsValue["f658"] = 1
    return FinishBlindMut(SystemValue, ProfileValue, InputValue, PlanValue, Allocator)
