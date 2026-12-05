from re import fullmatch as FullMatch

from convert.adapters.Fusion.Native.Graph.GraphChecks import RequireFields
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from interchange.Enums.EnumValues import ValueKind
from interchange.Records.RecordParameter import Expression, Parameter, ParameterValue


# dimensionless scale bindings need their own literal grammar without weakening existing length or angle parameter policies
def ReadScaleScalar(
    NodeValue: NativeNode, Catalog: dict[str, NativeNode], Owner: NativeNode | None
) -> Parameter:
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
            "isUserDefined": Owner is None,
            "name": "User Parameter" if Owner is None else "ScaleFactor",
        },
    )
    if Owner is None and NodeValue.Fields["dcParameter"] is not None:
        raise ValueError("Native Scale user factor has a feature binding")
    Amount = NumberValue(NodeValue.Fields["value"])
    if Amount <= 0:
        raise ValueError("Native Scale factors must be finite positive numbers")
    Source = TextValue(NodeValue.Fields["expression"])
    Target = Catalog.get(Source)
    if Target is not None:
        if (
            Owner is None
            or Target == NodeValue
            or Target.Fields["isUserDefined"] is not True
            or Target.Fields["unit"] != ""
            or Target.Fields["dcParameter"] is not None
            or TextValue(Target.Fields["expression"]) in Catalog
            or NumberValue(Target.Fields["value"]) != Amount
        ):
            raise ValueError(
                "Native Scale factor dependency is not a direct owned user reference"
            )
        Dependencies: tuple[str, ...] = (Target.Identity,)
    else:
        Match = FullMatch(
            r"\s*([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)\s*", Source
        )
        if Match is None or float(Match.group(1)) != Amount:
            raise ValueError(
                "Native Scale factor literal disagrees with its exact saved value"
            )
        Dependencies = ()
    return Parameter(
        NodeValue.Identity,
        TextValue(NodeValue.Fields["userName"]),
        ParameterValue(Amount, ValueKind.KNumber, ""),
        expression=Expression(Source, Dependencies, "fusion"),
        owner_id=Owner.Identity if Owner is not None else "",
        attributes={
            "comment": TextValue(NodeValue.Fields["comment"]),
            "native_name": TextValue(NodeValue.Fields["name"]),
        },
    )
