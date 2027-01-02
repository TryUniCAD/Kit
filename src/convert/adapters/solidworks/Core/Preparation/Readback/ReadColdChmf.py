from dataclasses import replace as ReplaceValue
from math import isclose as IsClose

from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdBoss import (
    ReadColdBoss,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdDriver import (
    ReadColdDriver,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdSketch import (
    ReadColdSketch,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import ChamferFeature
from interchange.geometry.Models.Selection import Selection


# reader picks sit on the stock depth or its middle within rounding of one display length
def ReadColdPick(PickValue: Selection, Depth: float) -> Selection:
    Point = PickValue.point
    if Point is None:
        raise ValueError("SOLIDWORKS cold chamfer pick has no model space point")
    Station = next(
        (
            Value
            for Value in (0.0, Depth / 2, Depth)
            if IsClose(Point.z, Value, rel_tol=0.0, abs_tol=1e-9)
        ),
        Point.z,
    )
    return ReplaceValue(
        PickValue,
        point=ReplaceValue(Point, z=Station),
        attributes=FreezeMapping(),
        provenance=None,
    )


# the chamfer keeps its boss both drivers and the two physical picks as editable owners
def ReadColdChmf(Document: CadDocument, NameValue: str) -> CadDocument:
    (BodyValue,), (Original,) = Document.bodies, Document.sketches
    Features = {Feature.id: Feature for Feature in Document.feature_timeline}
    Bevel = Features[BodyValue.final_feature_id]
    Definition = Bevel.definition
    if type(Definition) is not ChamferFeature or len(Bevel.input_feature_ids) != 1:
        raise ValueError("SOLIDWORKS cold chamfer requires its one preceding boss")
    BossValue = Features[Bevel.input_feature_ids[0]]
    Owned = {Parameter.id: Parameter for Parameter in Document.parameters}
    if (
        len(BossValue.parameter_ids) != 1
        or {*BossValue.parameter_ids, *Bevel.parameter_ids} != set(Owned)
        or BossValue.sketch_id != Original.id
    ):
        raise ValueError("SOLIDWORKS cold chamfer requires its actual dimensions")
    BossStep, Depth = ReadColdBoss(BossValue, Owned[BossValue.parameter_ids[0]])
    Drivers = tuple(
        ReadColdDriver(Owned[DriverId], Bevel.id) for DriverId in Bevel.parameter_ids
    )
    Paired = Definition.second_distance is not None
    if len(Drivers) != 1 + Paired:
        raise ValueError("SOLIDWORKS cold chamfer drivers disagree with its mode")
    Picks = {PickValue.id: PickValue for PickValue in Document.selections}
    return ColdPartDoc(
        Document,
        NameValue,
        (Depth, *Drivers),
        (ReadColdSketch(Original),),
        (
            BossStep,
            ReplaceValue(
                Bevel,
                order=1,
                definition=ReplaceValue(
                    Definition,
                    distance=Drivers[0].value,
                    second_distance=Drivers[1].value if Paired else None,
                ),
                attributes=FreezeMapping(),
                provenance=None,
            ),
        ),
        (ReplaceValue(BodyValue, name=BossStep.name),),
        tuple(
            ReadColdPick(Picks[PickId], float(Depth.value.value))
            for PickId in Bevel.selection_ids
        ),
    )
