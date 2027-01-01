from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedBodyRules import (
    SavedBodyRules,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.OffsetLink import (
    OffsetLink,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# plane wrappers need their own target boundary without widening saved sketch anchor admission
KPlaneRefHead = (
    *KAnchorContext,
    NativeField(
        "Branch",
        "constraint_hinge",
        BodyValue=(NativeField("Fail", "unsupported plane hinge reference"),),
        ModeValue="Context",
    ),
    NativeField(
        "Branch",
        "pattern_datum",
        BodyValue=(NativeField("Fail", "unsupported plane pattern reference"),),
        ModeValue="Context",
    ),
    *SavedBodyRules(
        (
            NativeField("Node", "f58", "moCompRefPlane_c"),
            NativeField(
                "Branch",
                "",
                BodyValue=(
                    NativeField("Fail", "plane wrapper requires its actual datum"),
                ),
                ModeValue="Expression",
                ExpressionValue=(
                    "compare",
                    ("NotIn",),
                    ("class_of", ("lookup", ("scope",), ("literal", "f58"))),
                    (
                        "sequence",
                        (("literal", "moCompRefPlane_c"), ("literal", "moCompFace_c")),
                    ),
                ),
            ),
        ),
        OffsetLink("f58", "moCompRefPlane_c"),
    ),
)
