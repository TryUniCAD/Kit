from dataclasses import dataclass as DataClass

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector


# separation and tool checks share one outline so they cannot disagree about a stock
@DataClass(frozen=True, slots=True)
class StockPrism:
    PlaneId: str
    LowPoint: tuple[float, float]
    HighPoint: tuple[float, float]
    BoxValue: BoundingBox


# only an axis aligned rectangle with one blind depth has bounds that follow from its drivers
def ReadStockPrism(Document: CadDocument, Stock: FeatureStep) -> StockPrism | None:
    Shape = Stock.definition
    (Profile,) = (
        RowValue for RowValue in Document.sketches if RowValue.id == Stock.sketch_id
    )
    Edges = tuple(
        Entity.geometry
        for Entity in Profile.entities
        if type(Entity.geometry) is LineGeometry and not Entity.construction
    )
    if (
        type(Shape) is not ExtrudeFeature
        or Shape != ExtrudeFeature(Shape.length)
        or Shape.length is None
        or Shape.length.unit != "mm"
        or not isinstance(Shape.length.value, float)
        or Shape.length.value <= 0
        or len(Edges) != 4
        or Profile.closed_profile_entity_ids
        != (tuple(Entity.id for Entity in Profile.entities),)
        or any(
            (RowValue.start.x == RowValue.end.x) is (RowValue.start.y == RowValue.end.y)
            for RowValue in Edges
        )
    ):
        return None
    Across, Upward = (
        sorted({getattr(RowValue.start, AxisName) for RowValue in Edges})
        for AxisName in ("x", "y")
    )
    if len(Across) != 2 or len(Upward) != 2:
        return None
    (Plane,) = (
        RowValue
        for RowValue in Document.support_planes
        if RowValue.id == Profile.support_plane_id
    )
    Frame, Depth = Plane.transform, Shape.length.value
    Corners = tuple(
        tuple(
            Origin + XAxis * XValue + YAxis * YValue + ZAxis * ZValue
            for Origin, XAxis, YAxis, ZAxis in zip(
                *(
                    (RowValue.x, RowValue.y, RowValue.z)
                    for RowValue in (
                        Frame.origin,
                        Frame.x_axis,
                        Frame.y_axis,
                        Frame.z_axis,
                    )
                ),
                strict=True,
            )
        )
        for XValue in Across
        for YValue in Upward
        for ZValue in (0.0, Depth)
    )
    return StockPrism(
        Plane.id,
        (Across[0], Upward[0]),
        (Across[1], Upward[1]),
        BoundingBox(
            *(
                SpaceVector(
                    *(Limit(RowValue) for RowValue in zip(*Corners, strict=True))
                )
                for Limit in (min, max)
            )
        ),
    )
