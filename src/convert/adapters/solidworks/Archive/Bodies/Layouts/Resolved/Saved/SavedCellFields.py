from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# loaders accept wider cells but only the measured four byte form has a proven meaning
KSavedCellFields = (
    NativeField(
        "Branch",
        "",
        BodyValue=(NativeField("Fail", "dynamic array element width other than 4"),),
        ModeValue="Expression",
        ExpressionValue=(
            "compare",
            ("NotEq",),
            ("lookup", ("scope",), ("literal", "elem")),
            ("literal", 4),
        ),
    ),
    NativeField("Scalar", "grow", "u32"),
    NativeField("Scalar", "mode", "u32"),
    NativeField(
        "Branch",
        "",
        BodyValue=(NativeField("Fail", "dynamic array mode other than 1 or 2"),),
        ModeValue="Expression",
        ExpressionValue=(
            "And",
            (
                "compare",
                ("NotEq",),
                ("lookup", ("scope",), ("literal", "mode")),
                ("literal", 1),
            ),
            (
                "compare",
                ("NotEq",),
                ("lookup", ("scope",), ("literal", "mode")),
                ("literal", 2),
            ),
        ),
    ),
    NativeField(
        "Array",
        "cells",
        "u32",
        BodyValue=(NativeField("Scalar", "value", "u32"),),
        CountValue="n_cells",
    ),
)
