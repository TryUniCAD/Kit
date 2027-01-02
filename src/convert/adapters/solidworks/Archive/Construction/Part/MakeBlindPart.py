from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartUnits,
)
from convert.adapters.solidworks.Archive.Construction.Part.FinishBlindMut import (
    FinishBlindMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartProfMut import (
    MakePartProfMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ProjectPlain import (
    ProjectPlain,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem


# the first complete donor free sdk candidate must synthesize every native stream from the actual neutral graph and explicit construction settings
def MakeBlindPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput
) -> PartCandidate:
    return MakeBlindPartFromPlan(DocumentValue, InputValue, ProjectPlain(DocumentValue))


# an admitted closed profile must use the same graph allocation linked stream writers and container path
def MakeBlindByPlan(
    DocumentValue: CadDocument,
    InputValue: PartBuildInput,
    PlanValue: BlindPlan,
    *,
    PocketValue: PocketPlan | None = None,
) -> PartCandidate:
    return MakeBoundBlind(
        DocumentValue.units, InputValue, PlanValue, PocketValue=PocketValue
    )


# the generated reader must prove the native plan with the same unit and owner checks before exposing drivers
def MakeBoundBlind(
    Units: UnitSystem,
    InputValue: PartBuildInput,
    PlanValue: BlindPlan,
    *,
    PocketValue: PocketPlan | None = None,
) -> PartCandidate:
    Additional = (
        (PocketValue.SketchName, PocketValue.FeatureName)
        if PocketValue is not None
        else ()
    )
    CheckPartUnits(Units, InputValue, PlanValue, Additional)
    Allocator = PersistentIds()
    SystemValue = MakePartBaseMut(InputValue, PlanValue, Allocator)
    ProfileValue = MakePartProfMut(SystemValue, InputValue, PlanValue, Allocator)
    return FinishBlindMut(
        SystemValue,
        ProfileValue,
        InputValue,
        PlanValue,
        Allocator,
        PocketValue=PocketValue,
    )


# existing rectangle and polygon callers need the established plan entry while its implementation follows the declaration naming limit
MakeBlindPartFromPlan = MakeBlindByPlan
