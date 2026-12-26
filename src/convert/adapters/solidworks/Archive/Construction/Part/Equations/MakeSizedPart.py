from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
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
from convert.adapters.solidworks.Archive.Construction.Part.MakePartProfMut import (
    MakePartProfMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.RectangleAnchors.MakeCornerMut import (
    MakeCornerMut,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.MakeRectDimsMut import (
    MakeRectDimsMut,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.MakeSketchKeys import (
    MakeSketchKeys,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.RectDimInput import (
    RectDimInput,
)
from interchange.document.Models.DocumentModel import CadDocument


# the anchored rectangle binds its sketch and boss dimension owners through the ordinary part builder
def MakeSizedPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput, PlanValue: SizedPlan
) -> PartCandidate:
    CheckPartInput(DocumentValue, InputValue, PlanValue)
    Margin = min(PlanValue.WidthValue, PlanValue.HeightValue) / 4.0
    Allocator = PersistentIds()
    SystemValue = MakePartBaseMut(InputValue, PlanValue, Allocator)
    ProfileValue = MakePartProfMut(SystemValue, InputValue, PlanValue, Allocator)
    Dimensions = MakeRectDimsMut(
        ProfileValue,
        RectDimInput(
            (PlanValue.WidthValue / 2.0, -Margin),
            (PlanValue.WidthValue + Margin, PlanValue.HeightValue / 2.0),
            InputValue.DesignIntent,
            InputValue.SelectedLeader,
            False,
        ),
        Allocator,
    )
    _ = MakeCornerMut(ProfileValue, SystemValue.OriginValue)
    return FinishBlindMut(
        SystemValue,
        ProfileValue,
        InputValue,
        PlanValue,
        Allocator,
        MakeSketchKeys(Dimensions, InputValue.DocumentUnits.LengthUnit),
        WidthDriver=Dimensions[0] if PlanValue.HasEquation else None,
    )
