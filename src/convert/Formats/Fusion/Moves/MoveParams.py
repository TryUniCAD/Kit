from collections.abc import Mapping
from convert.Formats.Fusion.Moves.MoveRecords import (
    MoveRecord,
    RequireFields,
    ResolveField,
)
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep


# each translation axis retains its reciprocal model parameter and current expression ownership
def ReadMoveParams(
    Graph: Mapping[int, MoveRecord],
    Document: CadDocument,
    StepValue: FeatureStep,
    Matrix: MoveRecord,
) -> tuple[str, str, str]:
    FeatureId = (
        int(StepValue.provenance.native_id) if StepValue.provenance is not None else -1
    )
    Identities: list[str] = []
    for AxisName in ("X", "Y", "Z"):
        Binding = ResolveField(
            Graph, Matrix, "translate" + AxisName, "DcDoubleParameter"
        )
        Model = ResolveField(Graph, Binding, "parameter", "Parameter")
        RequireFields(
            Binding,
            {
                "rrOwnerFeature": LocalRef(FeatureId),
                "rParentFeature": LocalRef(FeatureId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
            },
        )
        Matches = tuple(
            Value
            for Value in Document.parameters
            if Value.provenance is not None
            and Value.provenance.native_id == str(Model.ObjectId)
            and Value.owner_id == StepValue.id
            and Value.attributes.get("fusion.binding_id") == Binding.ObjectId
            and Value.attributes.get("fusion.native_role") == "Translate" + AxisName
        )
        if len(Matches) != 1 or Matches[0].expression is None:
            raise ValueError("Fusion Move axis parameter is missing or ambiguous")
        Param = Matches[0]
        Expression = Param.expression
        DisplayUnit = Param.attributes.get("fusion.display_unit")
        if Expression is None or not isinstance(DisplayUnit, str):
            raise ValueError("Fusion Move axis expression or unit is missing")
        RequireFields(
            Model,
            {
                "dcParameter": LocalRef(Binding.ObjectId),
                "name": "Translate" + AxisName,
                "expression": Expression.source,
                "unit": DisplayUnit,
                "value": Param.value.value,
            },
        )
        RequireFields(Binding, {"value": Param.value.value})
        Identities.append(Param.id)
    return Identities[0], Identities[1], Identities[2]
