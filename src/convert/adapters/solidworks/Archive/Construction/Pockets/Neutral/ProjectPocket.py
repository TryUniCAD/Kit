from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ProjectPlain import (
    ProjectPlain,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadCircGeom import (
    ReadCircGeom,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadRectSketch import (
    ReadRectSketch,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.CheckPocketWall import (
    CheckPocketWall,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ReadPocketDims import (
    ReadPocketDims,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ReadPocketEnd import (
    ReadPocketEnd,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ReadPocketMode import (
    ReadPocketMode,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.RequirePocket import (
    RequirePocket,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.PlaneExtAxis import GetExtVector


# the shared boss projection needs the validated stock as it existed before the cut
def ProjectPocket(DocumentValue: CadDocument) -> PocketPlan:
    RequirePocket(DocumentValue)
    Stock, Pocket = DocumentValue.feature_timeline
    Outline, Profile = DocumentValue.sketches
    StockDepth, CutDepth, Radial = ReadPocketDims(DocumentValue)
    Definition = Stock.definition
    if (
        type(Definition) is not ExtrudeFeature
        or Definition.length != StockDepth.value
        or Definition.symmetric is not False
        or Definition.reversed is not False
    ):
        raise ValueError("pocket stock requires one forward blind boss")
    if Definition.direction is not None:
        _ = GetExtVector(Definition.direction)
    StockDocument = ReplaceValue(
        DocumentValue,
        parameters=(StockDepth,),
        sketches=(Outline,),
        feature_timeline=(Stock,),
        bodies=(ReplaceValue(DocumentValue.bodies[0], final_feature_id=Stock.id),),
    )
    BossValue = ProjectPlain(StockDocument)
    if ReadLength(StockDepth.value) != BossValue.DepthValue:
        raise ValueError("pocket stock depth must match its driving length")
    Authored = ReadCircGeom(Profile, 1.0)
    CheckPocketWall(ReadRectSketch(Outline, 1.0), Authored)
    Circle = ReadCircGeom(Profile, 0.001)
    ModeValue = ReadPocketMode(Profile, Circle, Radial, Authored.RadiusValue)
    EndValue = ReadPocketEnd(Stock, Pocket, CutDepth)
    return PocketPlan(BossValue, Profile.name, Pocket.name, Circle, EndValue, ModeValue)
