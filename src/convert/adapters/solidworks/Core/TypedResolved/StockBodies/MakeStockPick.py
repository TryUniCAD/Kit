from convert.adapters.solidworks.Core.TypedResolved.StockBodies.StockScope import (
    StockScope,
)
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection, SelectPathElem


# the cut acts on the body as its boss left it so the pick names that earlier feature
def MakeStockPick(
    Scope: StockScope, CutStep: FeatureStep, Picked: FeatureStep
) -> Selection:
    return Selection(
        f"{CutStep.id}:body",
        f"{Picked.name} body",
        (SelectPathElem("feature", Picked.id, "body"),),
        query=FreezeMapping(
            {"role": "extrusion_scope", "native_producer_feature_id": Scope.PickedId}
        ),
        provenance=TypedProvenance(Scope.PickSpan, CutStep.id),
    )
