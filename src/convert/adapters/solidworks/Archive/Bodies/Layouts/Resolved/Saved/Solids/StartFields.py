from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# loader kinds one to five are proven and any other value must stop the reader
KStartKinds = (0, 1, 2, 3, 4, 5)

# start conditions name their own source because an offset keeps a dimension or a bare value
KStartFields = MappingProxyType(
    {
        "moFromEndSpec_c": (
            NativeField("Scalar", "t", "i32"),
            NativeField(
                "Branch",
                "",
                BodyValue=(NativeField("Fail", "unknown extrusion start kind"),),
                ModeValue="Expression",
                ExpressionValue=(
                    "Not",
                    (
                        "compare",
                        ("In",),
                        ("lookup", ("scope",), ("literal", "t")),
                        (
                            "sequence",
                            tuple(("literal", KindValue) for KindValue in KStartKinds),
                        ),
                    ),
                ),
            ),
            NativeField(
                "Branch",
                "",
                BodyValue=(NativeField("Node", "f08", "moRefWrapper_c"),),
                ModeValue="Expression",
                ExpressionValue=(
                    "compare",
                    ("In",),
                    ("lookup", ("scope",), ("literal", "t")),
                    ("sequence", (("literal", 1), ("literal", 2))),
                ),
            ),
            NativeField(
                "Branch",
                "",
                BodyValue=(
                    NativeField("Node", "f28", "moDisplayDim_c"),
                    NativeField("Scalar", "f20", "i32"),
                ),
                ModeValue="Expression",
                ExpressionValue=(
                    "compare",
                    ("In",),
                    ("lookup", ("scope",), ("literal", "t")),
                    ("sequence", (("literal", 3), ("literal", 5))),
                ),
            ),
            NativeField(
                "Branch",
                "t",
                BodyValue=(
                    NativeField("Scalar", "f18", "f64"),
                    NativeField("Scalar", "f20", "i32"),
                ),
                ModeValue="Equals",
                MaskValue=4,
            ),
        ),
    }
)
