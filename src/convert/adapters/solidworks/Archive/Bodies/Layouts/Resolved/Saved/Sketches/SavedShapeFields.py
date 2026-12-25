from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField


# point slots widen to a full word only when their short form holds the escape value
def PointSlotRules(NameValue: str) -> tuple[NativeField, ...]:
    return (
        NativeField("Scalar", NameValue + "_s", "u16"),
        NativeField(
            "Branch",
            NameValue + "_s",
            BodyValue=(NativeField("Scalar", NameValue, "i32"),),
            ModeValue="Equals",
            MaskValue=65535,
        ),
    )


# the loader tests bits one and four only so any other shape flag stays refused
KShapeFlagRules = (
    NativeField("Scalar", "flags", "u16"),
    NativeField(
        "Branch",
        "",
        BodyValue=(NativeField("Fail", "sketch curve flags with unknown bits"),),
        ModeValue="Expression",
        ExpressionValue=(
            "compare",
            ("NotIn",),
            ("lookup", ("scope",), ("literal", "flags")),
            (
                "sequence",
                (("literal", 0), ("literal", 1), ("literal", 4), ("literal", 5)),
            ),
        ),
    ),
)

# ellipses and slots own inline sketch slots that no line or arc rule describes
KSavedShapeFields = MappingProxyType(
    {
        "sgEllipseHandle": (NativeField("Base", "sk.sgEntHandle.Serialize"),),
        "sgSlot_c": (
            NativeField("Base", "sk.sg2DEnt.FUN_4c583460"),
            NativeField("Scalar", "fc0", "i32"),
            NativeField("Scalar", "fc4", "i32"),
            *(NativeField("Node", f"h{Index}", "sgEntHandle") for Index in range(6)),
        ),
        "sk.sgEllipse.Serialize": (
            NativeField("Base", "sk.sgSegment.FUN_4c590920"),
            NativeField("Scalar", "fd8", "i32"),
            *PointSlotRules("fdc"),
            *PointSlotRules("fe0"),
            *PointSlotRules("fe4"),
            *PointSlotRules("fe8"),
            *PointSlotRules("fec"),
        ),
    }
)
