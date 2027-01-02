from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# plane and face selections share the same reference metadata and solved plane geometry
KPlaneRefTail = (
    *KRefWrapperTailFields,
    NativeField("Scalar", "fb0", "f64"),
    NativeField("Scalar", "fb8", "f64"),
    NativeField("Scalar", "fc0", "f64"),
    NativeField("Scalar", "fc8", "f64"),
    NativeField("Embed", "fd0", "mgPoint_c.restore"),
    NativeField("Embed", "fe8", "mgVector_c.restore"),
    NativeField("Embed", "f100", "mgXform_c.restore"),
    NativeField("Embed", "f188", "mgPoint_c.restore"),
)

# an extrusion into an existing body can end at a separately referenced component plane
KSavedExtrudeFields = MappingProxyType(
    {
        "moICE_c": (NativeField("Base", "moExtrusion_c"),),
        "moPlaneRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58"),
            NativeField(
                "Branch",
                "",
                BodyValue=(
                    NativeField(
                        "Fail", "plane reference without a component plane or face"
                    ),
                ),
                ModeValue="Expression",
                ExpressionValue=(
                    "compare",
                    ("NotIn",),
                    ("class_of", ("lookup", ("scope",), ("literal", "f58"))),
                    (
                        "sequence",
                        (
                            ("literal", "moCompRefPlane_c"),
                            ("literal", "moCompFace_c"),
                        ),
                    ),
                ),
            ),
            *KPlaneRefTail,
        ),
    }
)
