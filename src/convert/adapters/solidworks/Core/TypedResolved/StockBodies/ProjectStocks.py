from dataclasses import replace as ReplaceValue
from itertools import combinations as PairValues

from convert.adapters.solidworks.Core.TypedResolved.StockBodies.IsStockHole import (
    IsStockHole,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.MakeStockBody import (
    MakeStockBody,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.MakeStockPick import (
    MakeStockPick,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.ReadStockPrism import (
    ReadStockPrism,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.StockScope import (
    StockScope,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.geometry.Models.BoundingBox import BoundingBox


# touching blocks merge on rebuild so only a positive gap keeps separate bodies
def IsApart(First: BoundingBox, Other: BoundingBox) -> bool:
    return any(
        HighValue < LowValue
        for Before, After in ((First, Other), (Other, First))
        for HighValue, LowValue in (
            (Before.maximum.x, After.minimum.x),
            (Before.maximum.y, After.minimum.y),
            (Before.maximum.z, After.minimum.z),
        )
    )


# stored atoms name the bodies and the authored sizes prove that they stay separate
def ProjectStocks(Document: CadDocument, Scope: StockScope | None) -> CadDocument:
    if Scope is None or Document.brep is not None or len(Document.bodies) != 1:
        return Document
    Steps = {
        Feature.attributes.get("native_object_id"): Feature
        for Feature in Document.feature_timeline
    }
    CutStep, Picked = Steps[Scope.CutId], Steps[Scope.PickedId]
    Bosses = tuple(Steps[Stock.FeatureId] for Stock in Scope.Stocks)
    Prisms = {
        BossStep.id: Prism
        for BossStep in Bosses
        if (Prism := ReadStockPrism(Document, BossStep)) is not None
    }
    if (
        len(Prisms) != len(Bosses)
        or not all(
            IsApart(First.BoxValue, Other.BoxValue)
            for First, Other in PairValues(Prisms.values(), 2)
        )
        or not IsStockHole(Document, Prisms[Picked.id], CutStep)
    ):
        return Document
    PickValue = MakeStockPick(Scope, CutStep, Picked)
    Changed = {
        **{
            BossStep.id: ReplaceValue(BossStep, operation=BooleanOp.KCreate)
            for BossStep in Bosses
        },
        CutStep.id: ReplaceValue(
            CutStep, selection_ids=(*CutStep.selection_ids, PickValue.id)
        ),
    }
    return ReplaceValue(
        Document,
        selections=(*Document.selections, PickValue),
        feature_timeline=tuple(
            Changed.get(Feature.id, Feature) for Feature in Document.feature_timeline
        ),
        bodies=tuple(
            MakeStockBody(
                Document.bodies[0],
                Stock,
                CutStep if BossStep is Picked else BossStep,
                Prisms[BossStep.id].BoxValue,
            )
            for Stock, BossStep in zip(Scope.Stocks, Bosses, strict=True)
        ),
    )
