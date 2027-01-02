from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Definition.Construction.MakePartDef import (
    MakePartDef,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt
from convert.adapters.solidworks.Core.Preparation.StockCut.MakeStockGraph import (
    MakeStockGraph,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockKeywords import (
    StockKeywords,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from interchange.document.Models.DocumentModel import CadDocument


# both authored supports and every operation name must pass the common part checks before identities are allocated
def MakeStockPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput, PlanValue: TwoStockPlan
) -> StockCandidate:
    FrontStock, RightStock = PlanValue.StockValues
    TreeValue = ReplaceValue(
        InputValue.SystemValue,
        PlaneNames=tuple(
            (
                AxisValue,
                (
                    RightStock.PlaneName
                    if AxisValue == RightStock.AxisValue
                    else NameValue
                ),
            )
            for AxisValue, NameValue in InputValue.SystemValue.PlaneNames
        ),
    )
    InputValue = ReplaceValue(InputValue, SystemValue=TreeValue)
    CheckPartInput(
        DocumentValue,
        InputValue,
        FrontStock,
        (
            RightStock.SketchName,
            RightStock.FeatureName,
            PlanValue.CutSketchName,
            PlanValue.CutName,
        ),
    )
    GraphValue = MakeStockGraph(InputValue, PlanValue)
    StreamsValue, _, _ = EmitPartArchive(
        GraphValue.SystemValue,
        GraphValue.RootValues,
        MakePartHeaders(GraphValue.SystemValue, InputValue, GraphValue.Allocator),
        MakePartDef(InputValue.DefinitionValue, InputValue.DensityValue),
        InputValue,
        StockKeywords(GraphValue, InputValue, PlanValue.NameValue),
    )
    return StockCandidate(StreamsValue, BuildSldprt(StreamsValue, FormatVersion=4))
