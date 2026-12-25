from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# mirrored bodies keep their plane and body choices with the matrices that place them
KBodyCopyFields = MappingProxyType(
    {
        "moDeleteBodyData_c": (
            NativeField("Embed", "f08", "rf.suObArray"),
            NativeField("Scalar", "f28", "i32"),
        ),
        "moDeleteBody_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f808", "moDeleteBodyData_c"),
        ),
        "moMatrixIndexHelper_c": (
            NativeField("Embed", "f10", "rf.suObArray"),
            NativeField("Embed", "f30", "rf.suObArray"),
            NativeField("Scalar", "f08", "i32"),
        ),
        "moMirrorSolid_c": (
            *KAnchorContext,
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f808", "moCompFace_c"),
            NativeField("Scalar", "f810", "i32"),
            NativeField("Scalar", "has_f818", "i32"),
            NativeField(
                "Branch",
                "has_f818",
                BodyValue=(
                    NativeField("Embed", "root818", "mgPoint_c.restore"),
                    NativeField("Embed", "normal818", "mgVector_c.restore"),
                ),
                ModeValue="Nonzero",
            ),
            NativeField("Embed", "f828", "rf.suObArray"),
            NativeField("Embed", "f848", "rf.suObArray"),
            NativeField("Scalar", "f9c0", "i32"),
            NativeField("Node", "f9a8", "moSurfaceRef_w"),
            NativeField("Node", "f9d0", "moMatrixIndexHelper_c"),
            NativeField("Scalar", "f9bc", "u8"),
            NativeField("Scalar", "f9c4", "i32"),
            NativeField("Scalar", "f9f8", "u8"),
            NativeField("Scalar", "f9c8", "u8"),
            NativeField("Scalar", "f9cc", "u8"),
            NativeField("Embed", "f888", "rf.suObArray"),
            NativeField(
                "Array",
                "f8d0",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "i32"),),
                CountValue="n8d0",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "f9b8", "u8"),
            NativeField("Node", "f9b0", "moSurfaceRef_w"),
            NativeField("Scalar", "has_f820", "i32"),
            NativeField(
                "Branch",
                "has_f820",
                BodyValue=(
                    NativeField("Embed", "root820", "mgPoint_c.restore"),
                    NativeField("Embed", "normal820", "mgVector_c.restore"),
                ),
                ModeValue="Nonzero",
            ),
        ),
        "moSolidRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58"),
            *KRefWrapperTailFields,
            NativeField("Scalar", "fb0", "u32"),
            NativeField("Scalar", "has_fc0", "i32"),
            NativeField(
                "Branch",
                "has_fc0",
                BodyValue=(
                    NativeField("Embed", "fc0", "mo_loadBodyFromArchive"),
                    NativeField("Embed", "attributes", "suObList"),
                ),
                ModeValue="Nonzero",
            ),
        ),
        "suUIntArray": (
            NativeField("Scalar", "n", "i32"),
            NativeField("Scalar", "grow", "i32"),
            NativeField(
                "Repeat",
                "items",
                BodyValue=(NativeField("Scalar", "v", "u32"),),
                CountValue="n",
                ModeValue="Positive",
            ),
        ),
    }
)
