from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KPartPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartLabels import PartLabels
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent


# the recipe and part name follow the first stock when a later feature extends it
def ReadPartLabels(
    PlanValue: KPartPlan | TwoStockPlan | ChmfPlan | OpenShellPlan | SweepIntent,
) -> PartLabels:
    if isinstance(PlanValue, SweepIntent):
        return PlanValue.LabelsValue
    if isinstance(PlanValue, (ChmfPlan, OpenShellPlan)):
        return PlanValue.StockValue
    if isinstance(PlanValue, TwoStockPlan):
        return PlanValue.StockValues[0]
    return PlanValue
