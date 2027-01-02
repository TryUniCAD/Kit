from dataclasses import replace as Replace
from typing import NamedTuple

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter, ParameterValue
from tests.Convert.Solidworks.PlainWriting.MakePlainDoc import MakePlainDoc


# independent input dimensions let archive checks distinguish the stock from material removed by the tool
class PocketCase(NamedTuple):
    Width: float
    Height: float
    StockDepth: float
    Center: tuple[float, float]
    Radius: float
    BlindDepth: float
    EditedDepth: float
    RadialMode: str | None


# the disclosed designs exercise separate radius diameter and free circles without requiring native inputs
KPocketCases = {
    "SdkPocketA": PocketCase(47.0, 33.0, 18.0, (4.0, -3.0), 5.6, 4.2, 6.8, "radius"),
    "SdkPocketWideBeta": PocketCase(
        77.4, 26.8, 11.7, (-7.0, 1.4), 3.4, 2.3, 5.3, "diameter"
    ),
    "SdkPocketFree": PocketCase(61.7, 37.9, 14.3, (7.4, 4.2), 4.1, 3.8, 7.9, None),
}


# a free circle must not inherit either the fixed centre or a hidden sketch driver
def MakeToolSketch(
    Model: PocketCase, PlaneId: str
) -> tuple[Sketch, tuple[Parameter, ...]]:
    Curve = CircleGeometry(PlaneVector(*Model.Center), Model.Radius)
    Entity = SketchEntity("edge/pocket", GeometryKind.KCircle, Curve)
    Profile = Sketch(
        "sketch/pocket",
        "PocketCircle",
        PlaneId,
        (Entity,),
        closed_profile_entity_ids=((Entity.id,),),
    )
    if Model.RadialMode is None:
        return Profile, ()
    Length = Model.Radius * (2 if Model.RadialMode == "diameter" else 1)
    Driver = Parameter(
        "parameter/pocket-radial",
        "D1",
        ParameterValue(Length, ValueKind.KLength, "mm"),
        ParameterRole.KDriving,
        owner_id=Profile.id,
    )
    Fixed = SketchRelation(
        "constraint/pocket-center", "fixed", (ConstraintRef(Entity.id, "center"),)
    )
    Radial = SketchRelation(
        "constraint/pocket-radial",
        Model.RadialMode,
        (ConstraintRef(Entity.id),),
        Driver.id,
    )
    return Replace(Profile, parameter_ids=(Driver.id,), constraints=(Fixed, Radial)), (
        Driver,
    )


# placing the cut driver first forces depth resolution by actual ownership instead of timeline position
def MakePocketDoc(Label: str, CutDepth: float | None = None) -> CadDocument:
    return MakePocketCase(Label, KPocketCases[Label], CutDepth)


# independent stock and cutter values expose tangent cases at the unit conversion boundary
def MakePocketCase(
    Label: str, Model: PocketCase, CutDepth: float | None = None
) -> CadDocument:
    Right, Upper = Model.Width / 2, Model.Height / 2
    Corners = ((-Right, -Upper), (Right, -Upper), (Right, Upper), (-Right, Upper))
    Original = MakePlainDoc(Label, Corners, Model.StockDepth)
    Stock = Replace(Original.feature_timeline[0], name="BaseBoss")
    Outline = Replace(Original.sketches[0], name="BossProfile")
    Profile, Radial = MakeToolSketch(Model, Original.support_planes[0].id)
    Value = ParameterValue(
        Model.BlindDepth if CutDepth is None else CutDepth, ValueKind.KLength, "mm"
    )
    Cutter = FeatureStep(
        "feature/pocket",
        "BlindPocket",
        FeatureKind.KExtrusion,
        1,
        input_feature_ids=(Stock.id,),
        sketch_id=Profile.id,
        parameter_ids=("parameter/pocket-depth",),
        operation=BooleanOp.KCutOperation,
        definition=ExtrudeFeature(
            Value, ExtrudeEnd.KBlind, False, direction=SpaceVector(0.0, 0.0, 1.0)
        ),
    )
    Driver = Parameter(
        Cutter.parameter_ids[0], "D1", Value, ParameterRole.KDriving, owner_id=Cutter.id
    )
    Solid = Replace(Original.bodies[0], name=Stock.name, final_feature_id=Cutter.id)
    return Replace(
        Original,
        parameters=(Driver, *Original.parameters, *Radial),
        sketches=(Outline, Profile),
        feature_timeline=(Stock, Cutter),
        bodies=(Solid,),
    )
