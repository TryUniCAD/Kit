from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireExtrusion import (
    RequireExtrude,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.Joined.CheckJoinedDoc import (
    CheckJoinedDoc,
)
from convert.adapters.solidworks.Core.Preparation.Joined.ReadJoinedName import (
    ReadJoinedName,
)
from convert.adapters.solidworks.Core.Preparation.Joined.ReadJoinStock import (
    ReadJoinStock,
)
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.document.Models.DocumentModel import CadDocument


# the stock reader can share the second blind geometry only after the actual join dependency is proven
def PlanJoined(DocumentValue: CadDocument) -> tuple[ThroughStock, ThroughStock]:
    CheckJoinedDoc(DocumentValue)
    NameValue = ReadJoinedName(DocumentValue)
    (Plane,) = DocumentValue.support_planes
    First, Second = DocumentValue.feature_timeline
    _ = RequireExtrude(Second, BooleanOp.KJoin, (First.id,))
    Profiles = {Profile.id: Profile for Profile in DocumentValue.sketches}
    Drivers = {Driver.owner_id: Driver for Driver in DocumentValue.parameters}
    if (
        First.sketch_id is None
        or Second.sketch_id is None
        or set(Profiles) != {First.sketch_id, Second.sketch_id}
        or set(Drivers) != {First.id, Second.id}
    ):
        raise ValueError("joined bosses must own distinct sketches and driving depths")
    Plate = ReadJoinStock(
        NameValue,
        First,
        Profiles[First.sketch_id],
        Plane,
        Drivers[First.id],
        f"{First.id}:historical-stock",
    )
    Raised = ReadJoinStock(
        NameValue,
        ReplaceValue(Second, operation=BooleanOp.KCreate, input_feature_ids=()),
        Profiles[Second.sketch_id],
        Plane,
        Drivers[Second.id],
        DocumentValue.bodies[0].id,
    )
    if not Plate.DepthValue < Raised.DepthValue or not all(
        Plate.VerticesValue[0][Index]
        < Raised.VerticesValue[0][Index]
        < Raised.VerticesValue[2][Index]
        < Plate.VerticesValue[2][Index]
        for Index in (0, 1)
    ):
        raise ValueError(
            "the joined boss must rise above the plate strictly inside its footprint"
        )
    return Plate, Raised
