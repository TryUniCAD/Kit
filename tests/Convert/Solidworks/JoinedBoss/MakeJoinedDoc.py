from dataclasses import replace as ReplaceValue
from hashlib import sha256 as HashBytes
from typing import TypeAlias

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureBody import DesignBody
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource
from tests.Convert.Solidworks.StockCut.MakeCutDoc import MakeStock, StockCase

# both depths are measured from the common front datum
KStockBounds: TypeAlias = tuple[float, float, float, float, float]


# share the rectangle construction but keep independent dimension owners and a single final body
def MakeJoinedDoc(
    NameValue: str, Plate: KStockBounds, Raised: KStockBounds
) -> CadDocument:
    Datum, Outline, FirstDepth, First = MakeStock(
        0, StockCase("PlateBoss", "PlateSketch", Plate[:4], Plate[4], "Front Plane")
    )
    _, Profile, NextDepth, Second = MakeStock(
        1, StockCase("SeedBoss", "SeedSketch", Raised[:4], Raised[4], Datum.name)
    )
    Joined = ReplaceValue(
        Second, input_feature_ids=(First.id,), operation=BooleanOp.KJoin
    )
    Identity = HashBytes(repr((NameValue, Plate, Raised)).encode()).hexdigest()
    return CadDocument(
        CadSource("kit.neutral", "authored joined bosses", Identity),
        (Configuration("config:default", "Default", active=True),),
        (FirstDepth, NextDepth),
        (Datum,),
        (Outline, ReplaceValue(Profile, support_plane_id=Datum.id)),
        (),
        (First, Joined),
        (DesignBody("body:result", Joined.name, Joined.id),),
        metadata={"name": NameValue},
    )
