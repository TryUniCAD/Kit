from convert.adapters.solidworks.Core.TypedResolved.StockBodies.HasOneRemnant import (
    HasOneRemnant,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.ReadStockPrism import (
    StockPrism,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# a cut that misses or divides its stock would change how many bodies exist
def IsStockHole(Document: CadDocument, Prism: StockPrism, CutStep: FeatureStep) -> bool:
    (Profile,) = (
        RowValue for RowValue in Document.sketches if RowValue.id == CutStep.sketch_id
    )
    if (
        CutStep.definition != ExtrudeFeature(None, ExtrudeEnd.KThroughAll)
        or Profile.support_plane_id != Prism.PlaneId
        or len(Profile.entities) != 1
        or Profile.entities[0].construction
    ):
        return False
    Circle = Profile.entities[0].geometry
    return type(Circle) is CircleGeometry and HasOneRemnant(
        Prism.LowPoint,
        Prism.HighPoint,
        (Circle.center.x, Circle.center.y),
        Circle.radius,
    )
