from dataclasses import astuple as AsTuple, replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ProjectRectDims import (
    ProjectRectDims,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from interchange.Enums.EnumValues import ParameterRole
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordParameter import Expression, Parameter
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.Sketch import Sketch


# the depth is an ordinary driver or the single supported half width relation
def PlanSizedRect(DocumentValue: CadDocument) -> SizedPlan:
    if (
        len(DocumentValue.parameters),
        len(DocumentValue.sketches),
        len(DocumentValue.feature_timeline),
    ) != (3, 1, 1):
        raise ValueError("sized part requires one dimensioned rectangle and boss")
    (SketchValue,) = DocumentValue.sketches
    (FeatureValue,) = DocumentValue.feature_timeline
    if len(SketchValue.parameter_ids) != 2 or len(FeatureValue.parameter_ids) != 1:
        raise ValueError("sized part requires actual width, height and depth owners")
    WidthId, HeightId = SketchValue.parameter_ids
    (DepthId,) = FeatureValue.parameter_ids
    Parameters = {Parameter.id: Parameter for Parameter in DocumentValue.parameters}
    if set(Parameters) != {WidthId, HeightId, DepthId} or len(Parameters) != 3:
        raise ValueError("sized part owners must have distinct parameter IDs")
    DepthValue = Parameters[DepthId]
    ExpressionValue = DepthValue.expression
    if ExpressionValue is not None:
        CheckHalfWidth(DepthValue, ExpressionValue, WidthId, SketchValue, FeatureValue)
        PlainDepth = ReplaceValue(
            DepthValue, role=ParameterRole.KDriving, expression=None
        )
        DocumentValue = ReplaceValue(
            DocumentValue,
            parameters=tuple(
                PlainDepth if Parameter is DepthValue else Parameter
                for Parameter in DocumentValue.parameters
            ),
        )
    PlanValue = ProjectRectDims(DocumentValue)
    if (
        DocumentValue.units != "mm"
        or PlanValue.PlaneName != "Front Plane"
        or PlanValue.IsReversed
        or PlanValue.VerticesValue[0] != (0.0, 0.0)
        or (Parameters[WidthId].name, Parameters[HeightId].name) != ("D1", "D2")
        or Parameters[DepthId].name != "D1"
        or ReadLength(Parameters[WidthId].value) != PlanValue.WidthValue
        or ReadLength(Parameters[HeightId].value) != PlanValue.HeightValue
        or (
            ExpressionValue is not None
            and PlanValue.DepthValue != PlanValue.WidthValue / 2.0
        )
    ):
        raise ValueError(
            "sizes or equation disagree with the anchored Front Plane boss"
        )
    return SizedPlan(*AsTuple(PlanValue), HasEquation=ExpressionValue is not None)


# the relation must name the actual width owner in printable native text
def CheckHalfWidth(
    DepthValue: Parameter,
    ExpressionValue: Expression,
    WidthId: str,
    SketchValue: Sketch,
    FeatureValue: FeatureStep,
) -> None:
    if (
        DepthValue.role != ParameterRole.KDerived
        or ExpressionValue.language != "solidworks"
        or ExpressionValue.parameter_ids != (WidthId,)
        or ExpressionValue.source != f'"D1@{SketchValue.name}" / 2'
        or any(
            not NameValue.isascii()
            or not NameValue.isprintable()
            or any(Character in NameValue for Character in ('"', "@", "\\"))
            for NameValue in (SketchValue.name, FeatureValue.name)
        )
    ):
        raise ValueError(
            "local equation must reference the actual width divided by two"
        )
