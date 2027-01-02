from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# opposing parameter and contour orders expose writers that bind radii by position instead of constraint ownership
def MakeRingDoc(
    Center: tuple[float, float] = (2.0, -3.0),
    Inner: float = 4.0,
    Outer: float = 9.0,
    Depth: float = 8.0,
    NameValue: str = "Ring",
) -> CadDocument:
    Origin = PlaneVector(*Center)
    Point = SketchEntity(
        "point/centre",
        GeometryKind.KPoint,
        PointGeometry(Origin),
        construction=True,
        fixed=True,
    )
    Datum = SupportPlane("plane/front", "Front Plane", Transform())
    SketchId = "sketch/profile"
    Circles = tuple(
        SketchEntity(
            f"ring/{Label}",
            GeometryKind.KCircle,
            CircleGeometry(Origin, Radius),
            attributes={"solidworks.center_sketch_entity_id": Point.id},
        )
        for Label, Radius in (("inner", Inner), ("outer", Outer))
    )
    Drivers = tuple(
        Parameter(
            f"parameter/{Label}",
            DriverName,
            ParameterValue(Radius, ValueKind.KLength, "mm"),
            ParameterRole.KDriving,
            owner_id=SketchId,
        )
        for Label, DriverName, Radius in (
            ("outer", "OuterRadius", Outer),
            ("inner", "InnerRadius", Inner),
        )
    )
    Profile = Sketch(
        SketchId,
        "RingProfile",
        Datum.id,
        (Point, *Circles),
        (
            SketchRelation("constraint/fix", "fixed", (ConstraintRef(Point.id),)),
            SketchRelation(
                "constraint/inner",
                "radius",
                (ConstraintRef(Circles[0].id),),
                Drivers[1].id,
            ),
            SketchRelation(
                "constraint/outer",
                "radius",
                (ConstraintRef(Circles[1].id),),
                Drivers[0].id,
            ),
        ),
        tuple(Driver.id for Driver in Drivers),
        tuple((Circle.id,) for Circle in Circles),
    )
    Length = Parameter(
        "parameter/depth",
        "D1",
        ParameterValue(Depth, ValueKind.KLength, "mm"),
        ParameterRole.KDriving,
        owner_id="feature/boss",
    )
    Feature = FeatureStep(
        Length.owner_id,
        "RingBoss",
        FeatureKind.KExtrusion,
        0,
        sketch_id=Profile.id,
        parameter_ids=(Length.id,),
        operation=BooleanOp.KCreate,
        definition=ExtrudeFeature(Length.value),
    )
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", "0" * 64),
        (Configuration("configuration/default", "Default", True),),
        (*Drivers, Length),
        (Datum,),
        (Profile,),
        (),
        (Feature,),
        (DesignBody("body/output", Feature.name, Feature.id),),
        metadata={"name": NameValue},
        units=UnitSystem.KMillimeter,
    )
