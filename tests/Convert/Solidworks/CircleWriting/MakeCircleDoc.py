from dataclasses import replace as ReplaceValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter, ParameterValue
from tests.Convert.Solidworks.PlainWriting.MakePlainDoc import MakePlainDoc


# the disclosed neutral circle geometry can be rebuilt without reading a native fixture
def MakeCircleDoc(
    NameValue: str,
    CenterValue: tuple[float, float],
    DriverValue: float,
    DepthValue: float,
    IsDiameter: bool,
) -> CadDocument:
    Document = MakePlainDoc(
        NameValue, ((0.0, 0.0), (10.0, 0.0), (0.0, 10.0)), DepthValue
    )
    (SketchValue,) = Document.sketches
    ArcId = "circle/analytic"
    RadialId = "parameter/radial"
    CircleValue = SketchEntity(
        ArcId,
        GeometryKind.KCircle,
        CircleGeometry(
            PlaneVector(*CenterValue), DriverValue / 2 if IsDiameter else DriverValue
        ),
    )
    Relations = (
        SketchRelation("relation/center", "fixed", (ConstraintRef(ArcId, "center"),)),
        SketchRelation(
            "relation/radial",
            "diameter" if IsDiameter else "radius",
            (ConstraintRef(ArcId),),
            RadialId,
        ),
    )
    RadialValue = Parameter(
        RadialId,
        "D1",
        ParameterValue(DriverValue, ValueKind.KLength, "mm"),
        ParameterRole.KDriving,
        owner_id=SketchValue.id,
    )
    return ReplaceValue(
        Document,
        sketches=(
            ReplaceValue(
                SketchValue,
                entities=(CircleValue,),
                constraints=Relations,
                parameter_ids=(RadialId,),
                closed_profile_entity_ids=((ArcId,),),
            ),
        ),
        parameters=(*Document.parameters, RadialValue),
    )
