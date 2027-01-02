from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KPartPlan,
)
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Core.Preparation.Chamfers.PlanChmfPart import (
    PlanChmfPart,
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
from convert.adapters.solidworks.Core.Preparation.Shells.PlanOpenShell import (
    PlanOpenShell,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.PlanTwoStocks import (
    PlanTwoStocks,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.PlanSweepPart import (
    PlanSweepPart,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.document.Models.DocumentModel import CadDocument


# selection and preparation must agree on one planner for each authored part profile
def PlanNative(
    DocumentValue: CadDocument,
) -> KPartPlan | TwoStockPlan | ChmfPlan | OpenShellPlan | SweepIntent:
    if any(
        StepValue.kind == FeatureKind.KSweep
        for StepValue in DocumentValue.feature_timeline
    ):
        return PlanSweepPart(DocumentValue)
    if any(
        StepValue.kind == FeatureKind.KChamfer
        for StepValue in DocumentValue.feature_timeline
    ):
        return PlanChmfPart(DocumentValue)
    if any(
        StepValue.kind == FeatureKind.KShell
        for StepValue in DocumentValue.feature_timeline
    ):
        return PlanOpenShell(DocumentValue)
    if any(
        StepValue.operation == BooleanOp.KCutOperation
        for StepValue in DocumentValue.feature_timeline
    ):
        return PlanTwoStocks(DocumentValue)
    if IsSizedPart(DocumentValue):
        return PlanSizedPart(DocumentValue)
    if IsCirclePart(DocumentValue):
        return PlanCircle(DocumentValue)
    if IsEllipsePart(DocumentValue):
        return PlanEllipse(DocumentValue)
    return PlanPartWrite(DocumentValue)
