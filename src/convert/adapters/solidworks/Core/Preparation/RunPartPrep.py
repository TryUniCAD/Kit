from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Chamfers.MakeChmfPart import (
    MakeChmfPart,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePlannedPart import (
    MakePlannedPart,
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
from convert.adapters.solidworks.Archive.Construction.Shells.MakeShellPart import (
    MakeShellPart,
)
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Core.Preparation.BindPartIntent import BindPartIntent
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.ReadPartLabels import ReadPartLabels
from convert.adapters.solidworks.Core.Preparation.StockCut.MakeStockPart import (
    MakeStockPart,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Archive.Construction.Sweeps.SweepPart import SweepPart
from convert.adapters.solidworks.Core.Preparation.Sweeps.BuildSweepPart import (
    BuildSweepPart,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from interchange.document.Models.DocumentModel import CadDocument


# both part preparation paths must use the actual projected model and enforce configuration and final file ownership together
def RunPartPrep(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    PlanValue: KPartPlan | TwoStockPlan | ChmfPlan | OpenShellPlan | SweepIntent,
    RecipeValue: PartBuildInput,
    SettingsValue: WriteOptions,
) -> PartCandidate | StockCandidate | SweepPart:
    LabelsValue = ReadPartLabels(PlanValue)
    ConfigValue = DocumentValue.configurations[0]
    if SettingsValue.configuration not in (
        None,
        ConfigValue.id,
        ConfigValue.name,
    ):
        raise ValueError("requested write configuration is unavailable")
    OutputValue = FinalPartPath(
        TargetValue, SettingsValue, RecipeValue.OutputValue, LabelsValue.NameValue
    )
    InputValue = BindPartIntent(DocumentValue, LabelsValue, RecipeValue, OutputValue)
    if isinstance(PlanValue, SweepIntent):
        return BuildSweepPart(DocumentValue, InputValue, PlanValue)
    if isinstance(PlanValue, ChmfPlan):
        return MakeChmfPart(DocumentValue, InputValue, PlanValue)
    if isinstance(PlanValue, OpenShellPlan):
        return MakeShellPart(DocumentValue, InputValue, PlanValue)
    if isinstance(PlanValue, TwoStockPlan):
        return MakeStockPart(DocumentValue, InputValue, PlanValue)
    return MakePlannedPart(DocumentValue, InputValue, PlanValue)
