from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# face wrappers must keep their stamped component and surface bounds without admitting kernel branches
KSavedFaceFields = MappingProxyType(
    {
        "moCompFace_c": (
            NativeField("Base", "moCompRef_c"),
            NativeField("Scalar", "opt", "u8"),
            NativeField("Node", "entity", "moFaceRef_c"),
            NativeField("Node", "ext", "moExtObject_c"),
        ),
        "moSingleFaceRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58", "moCompFace_c"),
            *KRefWrapperTailFields,
            NativeField("Scalar", "v0", "f64"),
            NativeField("Scalar", "v1", "f64"),
            NativeField("Scalar", "v2", "f64"),
            NativeField("Scalar", "v3", "f64"),
            NativeField("Scalar", "kernel", "i32"),
            NativeField(
                "Branch",
                "kernel",
                BodyValue=(NativeField("Fail", "surface kernel branch"),),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "fd0", "u32"),
            NativeField("Scalar", "single", "i32"),
        ),
    }
)
