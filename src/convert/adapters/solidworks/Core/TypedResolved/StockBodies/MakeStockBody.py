from convert.adapters.solidworks.Core.TypedResolved.StockBodies.StockScope import (
    StockAtom,
)
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.Records.RecordTopology import TopologyCounts


# the stored atom number identifies a body even after a later cut changes its final feature
def MakeStockBody(
    Shared: DesignBody, Stock: StockAtom, Final: FeatureStep, BoxValue: BoundingBox
) -> DesignBody:
    return DesignBody(
        f"sldprt:body:{Stock.AtomId}",
        Final.name,
        Final.id,
        TopologyCounts(solid_count=1, bounding_box=BoxValue),
        provenance=TypedProvenance(Stock.SpanValue, str(Stock.AtomId)),
        attributes=FreezeMapping(
            {
                **Shared.attributes,
                "native_object_id": Final.attributes["native_object_id"],
                "native_body_atom_id": Stock.AtomId,
            }
        ),
    )
