from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField


# ordinary object tags allow nulls and unrelated classes where intersection operands require exact owners
def AxisOwnerRules(FieldName: str, ClassName: str) -> tuple[NativeField, ...]:
    Operand = ("lookup", ("scope",), ("literal", FieldName))
    return (
        NativeField("Node", FieldName, ClassName),
        NativeField(
            "Branch",
            "",
            OtherValue=(
                NativeField("Fail", f"axis field {FieldName} requires {ClassName}"),
            ),
            ModeValue="Expression",
            ExpressionValue=(
                "And",
                ("is_node", Operand),
                ("compare", ("Eq",), ("class_of", Operand), ("literal", ClassName)),
            ),
        ),
    )
