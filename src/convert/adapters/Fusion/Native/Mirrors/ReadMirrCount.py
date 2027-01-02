from convert.adapters.Fusion.Native.Graph.GraphChecks import RequireFields
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from interchange.Enums.EnumValues import ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue, Expression


# mirror instance count is an owned exact integer rather than a free user scale factor
def ReadMirrCount(NodeValue: NativeNode, Owner: NativeNode) -> Parameter:
    RequireFields(
        NodeValue,
        {
            "unit": "",
            "isDirty": False,
            "isDriven": False,
            "isExternal": False,
            "isOrphan": False,
            "expressionType": 0,
            "booleanValue": False,
            "textValue": "",
            "isUserDefined": False,
            "value": 2.0,
            "expression": "2",
        },
    )
    return Parameter(
        NodeValue.Identity,
        TextValue(NodeValue.Fields["userName"]),
        ParameterValue(NumberValue(NodeValue.Fields["value"]), ValueKind.KNumber, ""),
        expression=Expression("2", (), "fusion"),
        owner_id=Owner.Identity,
        attributes={
            "comment": TextValue(NodeValue.Fields["comment"]),
            "native_name": TextValue(NodeValue.Fields["name"]),
        },
    )
