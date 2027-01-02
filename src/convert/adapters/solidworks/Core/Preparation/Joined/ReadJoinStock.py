from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.ReadStockInput import (
    ReadStockInput,
)
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordParameter import Parameter
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane


# the shared stock reader checks metres but rounding can hide a gap between the authored millimetre endpoints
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
    LocalIds = (
        *(Entity.id for Entity in Profile.entities),
        *(Relation.id for Relation in Profile.constraints),
    )
    if len(set(LocalIds)) != len(LocalIds) or any(
        not Label.strip() for Label in LocalIds
    ):
        raise ValueError(
            "joined sketch members require distinct nonempty local identities"
        )
    Stock = ReadStockInput(NameValue, Feature, Profile, Plane, Driver, "z", BodyId)
    Lines = {
        Entity.id: Entity.geometry
        for Entity in Profile.entities
        if type(Entity.geometry) is LineGeometry
    }
    Outline = tuple(Lines[Label] for Label in Profile.closed_profile_entity_ids[0])
    if any(
        Outline[Index - 1].end != Segment.start for Index, Segment in enumerate(Outline)
    ):
        raise ValueError(
            "joined profile endpoints must coincide in the original millimetres"
        )
    if ReadLength(Driver.value) != Stock.DepthValue or not all(
        IsFinite(Extent) and Extent > 1e-7
        for Extent in (Stock.WidthValue, Stock.HeightValue, Stock.DepthValue)
    ):
        raise ValueError(
            "each joined stock needs a finite positive box and an independent depth"
        )
    return Stock
