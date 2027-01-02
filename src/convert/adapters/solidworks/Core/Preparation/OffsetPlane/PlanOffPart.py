from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetInput import (
    OffsetInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ProjectCircle import (
    ProjectCircle,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffIntent import (
    ReadOffIntent,
)
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import RefPlaneFeature


# reusing the ordinary circle projection is safe only after proving which datum supports the original sketch and boss
def PlanOffPart(DocumentValue: CadDocument) -> tuple[CirclePlan, OffsetInput]:
    CheckPlainScope(DocumentValue)
    DocumentValue.assert_valid()
    if (
        DocumentValue.units != "mm"
        or set(DocumentValue.metadata) != {"name"}
        or not DocumentValue.capabilities <= KPartWriteCaps
        or len(DocumentValue.support_planes) != 2
        or len(DocumentValue.feature_timeline) != 2
        or len(DocumentValue.parameters) != 3
        or len(DocumentValue.sketches) != 1
    ):
        raise ValueError(
            "offset preparation requires one named millimetre part with two supports and three drivers"
        )
    OffsetStep, BossStep = DocumentValue.feature_timeline
    SketchValue = DocumentValue.sketches[0]
    Definition = OffsetStep.definition
    if (
        type(Definition) is not RefPlaneFeature
        or OffsetStep.order >= BossStep.order
        or len(OffsetStep.parameter_ids) != 1
        or BossStep.input_feature_ids != (OffsetStep.id,)
        or BossStep.OutputBodyIds
        or SketchValue.support_plane_id != Definition.support_plane_id
        or SketchValue.id in (OffsetStep.id, BossStep.id)
        or any(
            RuleValue.provenance is not None
            or RuleValue.driving is not True
            or RuleValue.suppressed is not False
            for RuleValue in SketchValue.constraints
        )
    ):
        raise ValueError("offset preparation requires an ordered datum sketch and boss")
    Planes = {Plane.id: Plane for Plane in DocumentValue.support_planes}
    Parameters = {Param.id: Param for Param in DocumentValue.parameters}
    BaseValue = Planes.get(Definition.reference_plane_id)
    CarrierValue = Planes.get(Definition.support_plane_id)
    Driver = Parameters.get(OffsetStep.parameter_ids[0])
    if BaseValue is None or CarrierValue is None or Driver is None:
        raise ValueError("offset plane has a dangling support or driving parameter")
    DatumValue = ReadOffIntent(OffsetStep, BaseValue, CarrierValue, Driver)
    PlanValue = ProjectCircle(
        ReplaceValue(
            DocumentValue,
            support_planes=(BaseValue,),
            sketches=(ReplaceValue(SketchValue, support_plane_id=BaseValue.id),),
            feature_timeline=(ReplaceValue(BossStep, input_feature_ids=()),),
            parameters=tuple(
                Param for Param in DocumentValue.parameters if Param is not Driver
            ),
        )
    )
    if (
        PlanValue.IsDiameter
        or PlanValue.CircleValue.CenterValue != (0.0, 0.0)
        or PlanValue.IsReversed
        or ReadLength(Parameters[PlanValue.ParameterId].value) != PlanValue.DepthValue
    ):
        raise ValueError(
            "offset sketch requires a centred radius and forward blind boss"
        )
    return PlanValue, DatumValue
