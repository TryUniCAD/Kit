from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# datum operands need their stamped vertex and edge identities beside the stored coordinates
KDatumRefFields = MappingProxyType(
    {
        "moCompEdge_c": (
            NativeField("Base", "moCompRef_c"),
            NativeField("Scalar", "opt", "u8"),
            NativeField("Node", "entity", "moEdgeRef_c"),
            NativeField("Node", "ext", "moExtObject_c"),
            NativeField("Scalar", "flags", "i32"),
            NativeField("Embed", "p", "mgPoint_c.restore"),
            NativeField("Embed", "q", "mgPoint_c.restore"),
            NativeField("Scalar", "attr", "u32"),
            NativeField("Scalar", "count", "i32"),
        ),
        "moCompRefPoint_c": (
            NativeField("Base", "moCompFeature_c"),
            NativeField("Node", "ff8"),
        ),
        "moCompVertex_c": (
            NativeField("Base", "moCompRef_c"),
            NativeField("Scalar", "opt", "u8"),
            NativeField("Node", "entity", "moVertexRef_c"),
            NativeField("Node", "ext", "moExtObject_c"),
        ),
        "moEdgeRef_c": (NativeField("Base", "moBEntRef_c"),),
        "moLineRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58", "moCompEdge_c"),
            *KRefWrapperTailFields,
            NativeField("Scalar", "u", "f64"),
            NativeField("Scalar", "v", "f64"),
            NativeField("Embed", "root", "mgPoint_c.restore"),
            NativeField("Embed", "axis", "mgVector_c.restore"),
            NativeField("Scalar", "flag", "u8"),
        ),
        "moPointRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58"),
            *KRefWrapperTailFields,
            NativeField("Embed", "position", "mgPoint_c.restore"),
        ),
        "moVertexRef_c": (
            NativeField("Base", "moBEntRef_c"),
            NativeField("Scalar", "has_point", "i32"),
            NativeField(
                "Branch",
                "has_point",
                BodyValue=(NativeField("Embed", "position", "mgPoint_c.operator>>"),),
                ModeValue="Nonzero",
            ),
        ),
    }
)
