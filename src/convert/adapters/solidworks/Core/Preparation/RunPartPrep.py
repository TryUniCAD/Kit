from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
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
from convert.adapters.solidworks.Core.Preparation.BindPartIntent import BindPartIntent
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.StockCut.MakeStockPart import (
    MakeStockPart,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from interchange.document.Models.DocumentModel import CadDocument


# both part preparation paths must use the actual projected model and enforce configuration and final file ownership together
def RunPartPrep(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    PlanValue: KPartPlan | TwoStockPlan,
    RecipeValue: PartBuildInput,
    SettingsValue: WriteOptions,
) -> PartCandidate | StockCandidate:
    ConfigValue = DocumentValue.configurations[0]
    if SettingsValue.configuration not in (
        None,
        ConfigValue.id,
        ConfigValue.name,
    ):
        raise ValueError("requested write configuration is unavailable")
    OutputValue = FinalPartPath(
        TargetValue, SettingsValue, RecipeValue.OutputValue, PlanValue.NameValue
    )
    if isinstance(PlanValue, TwoStockPlan):
        InputValue = BindPartIntent(
            DocumentValue, PlanValue.StockValues[0], RecipeValue, OutputValue
        )
        return MakeStockPart(DocumentValue, InputValue, PlanValue)
    InputValue = BindPartIntent(DocumentValue, PlanValue, RecipeValue, OutputValue)
    return MakePlannedPart(DocumentValue, InputValue, PlanValue)
