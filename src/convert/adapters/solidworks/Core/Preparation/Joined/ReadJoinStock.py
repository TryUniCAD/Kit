from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.Joined.CheckJoinLoop import (
    CheckJoinLoop,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.ReadStockInput import (
    ReadStockInput,
)
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordParameter import Parameter
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane


# each rectangular boss needs its own independent driver and positive spans on the common front plane
def ReadJoinStock(
    NameValue: str,
    Feature: FeatureStep,
    Profile: Sketch,
    Plane: SupportPlane,
    Driver: Parameter,
    BodyId: str,
) -> ThroughStock:
    if (
        Profile.support_plane_id != Plane.id
        or Feature.sketch_id != Profile.id
        or Feature.parameter_ids != (Driver.id,)
    ):
        raise ValueError(
            "each joined profile needs its own feature and depth on the same Front plane"
        )
    Stock = ReadStockInput(
        NameValue, Feature, Profile, Plane, Driver, "z", BodyId, AllowMetres=True
    )
    CheckJoinLoop(Profile, Stock)
    if ReadLength(Driver.value) != Stock.DepthValue or not all(
        IsFinite(Extent) and Extent > 1e-7
        for Extent in (Stock.WidthValue, Stock.HeightValue, Stock.DepthValue)
    ):
        raise ValueError(
            "each joined stock needs a finite positive box and an independent depth"
        )
    return Stock
