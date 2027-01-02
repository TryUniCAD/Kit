from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField


# generated offsets require concrete datum and distance links even when the archive reuses an earlier object
def OffsetLink(NameValue: str, ClassValue: str) -> tuple[NativeField, ...]:
    Selection = ("lookup", ("scope",), ("literal", NameValue))
    return (
        NativeField("Node", NameValue, ClassValue),
        NativeField(
            "Branch",
            "",
            OtherValue=(
                NativeField("Fail", f"generated offset requires {ClassValue}"),
            ),
            ModeValue="Expression",
            ExpressionValue=(
                "And",
                ("is_node", Selection),
                ("compare", ("Eq",), ("class_of", Selection), ("literal", ClassValue)),
            ),
        ),
    )
