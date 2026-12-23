from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Parameters.ParamExpression import ParamExpression
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep


# actual native bindings must match existing neutral owners exact internal values roles units formulas and direct dependencies without replacing parameters
def ReadHoleParams(
    Document: CadDocument,
    Graph: NativeGraph,
    Proof: HoleIntentProof,
    StepValue: FeatureStep,
) -> tuple[str, str, str]:
    Table = ResolveField(
        Graph, Proof.Context.Component, "rParameterTable", "ParameterTable"
    )
    Params = LinkedNodes(Graph, Table, "children")
    SameNodes(Params, Graph.ByClass("Parameter"))
    Catalog = {TextValue(Value.Fields["userName"]): Value for Value in Params}
    Neutral = {
        Value.provenance.native_id: Value
        for Value in Document.parameters
        if Value.provenance is not None
    }
    if (
        len(Catalog) != len(Params)
        or "" in Catalog
        or len(Neutral) != len(Document.parameters)
        or set(Neutral) != {str(Value.ObjectId) for Value in Params}
    ):
        raise ValueError("Hole native and neutral parameter rosters differ")
    Result: list[str] = []
    for FieldName, RoleName, UnitName, NeutralUnit in (
        ("rHoleDiameter", "HoleDiameter", "mm", "cm"),
        ("rHoleDepth", "HoleDepth", "mm", "cm"),
        ("rTipAngle", "TipAngle", "deg", "rad"),
    ):
        Binding = ResolveField(Graph, Proof.Feature, FieldName, "DcDoubleParameter")
        Param = ResolveField(Graph, Binding, "parameter", "Parameter")
        RequireFields(
            Binding,
            {
                "rrOwnerFeature": LocalRef(Proof.Feature.ObjectId),
                "rParentFeature": LocalRef(Proof.Feature.ObjectId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
            },
        )
        RequireFields(
            Param,
            {
                "dcParameter": LocalRef(Binding.ObjectId),
                "rParent": LocalRef(Table.ObjectId),
                "name": RoleName,
                "unit": UnitName,
                "isUserDefined": False,
                "isDriven": False,
                "isExternal": False,
                "isOrphan": False,
                "isDirty": False,
            },
        )
        Projected = Neutral[str(Param.ObjectId)]
        if (
            Projected.owner_id != StepValue.id
            or Projected.id not in StepValue.parameter_ids
            or Projected.value.unit != NeutralUnit
            or Projected.value.value != NumberValue(Param.Fields["value"])
            or NumberValue(Binding.Fields["value"]) != Projected.value.value
            or Projected.expression is None
        ):
            raise ValueError("Hole bound parameter has another owner value or unit")
        Expression = ParamExpression(Param, Catalog)
        Target = Catalog.get(Expression.source)
        if Target is not None:
            RequireFields(
                Target,
                {
                    "rParent": LocalRef(Table.ObjectId),
                    "isUserDefined": True,
                    "dcParameter": None,
                    "unit": UnitName,
                    "isDriven": False,
                    "isExternal": False,
                    "isOrphan": False,
                    "isDirty": False,
                },
            )
            _ = ParamExpression(Target, Catalog)
            if NumberValue(Target.Fields["value"]) != NumberValue(
                Param.Fields["value"]
            ):
                raise ValueError(
                    "Hole direct user parameter value differs from its owned model binding"
                )
        if (
            Projected.expression.source != Expression.source
            or Projected.expression.parameter_ids
            != ((Neutral[str(Target.ObjectId)].id,) if Target is not None else ())
            or Projected.name != Param.Fields["userName"]
        ):
            raise ValueError("Hole neutral expression or dependency identity differs")
        Result.append(Projected.id)
    if len(set(Result)) != 3 or set(Result) != set(StepValue.parameter_ids):
        raise ValueError("Hole controls do not retain three distinct owned bindings")
    return Result[0], Result[1], Result[2]
