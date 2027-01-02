from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinFootprint import (
    JoinFootprint,
)
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# the contour uses its decoded starting corner and its own axis relations rather than coincident plate edges
def JoinProfile(Stock: ThroughStock, PlaneId: str) -> Sketch:
    Corners = JoinFootprint(Stock)
    Edges = tuple(
        SketchEntity(
            f"{Stock.SketchId}:edge:{Index}",
            GeometryKind.KLine,
            LineGeometry(Start, Finish),
        )
        for Index, (Start, Finish) in enumerate(
            zip(Corners, (*Corners[1:], Corners[0]), strict=True)
        )
    )
    Rules = tuple(
        SketchRelation(
            f"{EdgeValue.id}:axis",
            "horizontal" if Start.y == Finish.y else "vertical",
            (ConstraintRef(EdgeValue.id),),
        )
        for EdgeValue, Start, Finish in zip(
            Edges, Corners, (*Corners[1:], Corners[0]), strict=True
        )
    )
    return Sketch(
        Stock.SketchId,
        Stock.SketchName,
        PlaneId,
        Edges,
        Rules,
        closed_profile_entity_ids=(tuple(EdgeValue.id for EdgeValue in Edges),),
    )


# both blind ends are absolute metres and the raised feature depends on the earlier extrusion
def JoinStep(Stock: ThroughStock, Parent: str | None) -> tuple[Parameter, FeatureStep]:
    Length = ParameterValue(Stock.DepthValue, ValueKind.KLength, "m")
    Driver = Parameter(
        Stock.ParameterId, Stock.DepthName, Length, owner_id=Stock.FeatureId
    )
    Feature = FeatureStep(
        Stock.FeatureId,
        Stock.FeatureName,
        FeatureKind.KExtrusion,
        0 if Parent is None else 1,
        sketch_id=Stock.SketchId,
        parameter_ids=(Driver.id,),
        input_feature_ids=() if Parent is None else (Parent,),
        operation=BooleanOp.KCreate if Parent is None else BooleanOp.KJoin,
        definition=ExtrudeFeature(Length),
    )
    return Driver, Feature


# the same neutral model must be sufficient to construct the verified history without a captured stream
def JoinedDesign(
    Source: CadSource, Plate: ThroughStock, Raised: ThroughStock, PlaneId: str
) -> CadDocument:
    Datum = SupportPlane(PlaneId, Plate.PlaneName, Transform())
    First, BaseStep = JoinStep(Plate, None)
    Second, RiseStep = JoinStep(Raised, BaseStep.id)
    return CadDocument(
        Source,
        (Configuration("sldprt:configuration:0", Plate.ConfigName, active=True),),
        (First, Second),
        (Datum,),
        (JoinProfile(Plate, Datum.id), JoinProfile(Raised, Datum.id)),
        (),
        (BaseStep, RiseStep),
        (DesignBody(Raised.BodyId, Raised.FeatureName, Raised.FeatureId),),
        metadata={"name": Plate.NameValue},
    )
