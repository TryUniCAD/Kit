from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# whole body operations keep their driving inputs beside the shared solid feature record
KToolFields = MappingProxyType(
    {
        "moCombineBodies_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f808", "moCompSolidBody_c"),
            NativeField("Embed", "f810", "rf.suObArray"),
            NativeField("Scalar", "f830", "i32"),
            NativeField("Scalar", "f840", "u8"),
        ),
        "moCoordSysRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58"),
            *KRefWrapperTailFields,
            NativeField("Embed", "fb0", "mgXform_c.restore"),
        ),
        "moDome_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Scalar", "f860", "i32"),
            NativeField("Scalar", "f864", "i32"),
            NativeField("Node", "f858", "moDisplayDistanceDim_c"),
            NativeField("Node", "f840", "suObList"),
            NativeField("Node", "f848", "moRefWrapper_c"),
            NativeField("Node", "f850", "moRefWrapper_c"),
            NativeField("Scalar", "f868", "i32"),
        ),
        "moScale_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Scalar", "f814", "i32"),
            NativeField("Embed", "f818", "mgVector_c.restore"),
            NativeField("Scalar", "f810", "i32"),
            NativeField("Node", "f830", "moCoordSysRef_w"),
            NativeField("Embed", "f838", "rf.suObArray"),
        ),
        "moShell_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f828", "suObList"),
            NativeField("Node", "f818", "moDisplayDim_c"),
            NativeField("Scalar", "f820", "u8"),
            NativeField("Node", "f830", "suObList"),
            NativeField("Node", "f838", "suObList"),
            NativeField("Node", "f848", "moCompEdge_c"),
            NativeField("Node", "f850", "moCompSolidBody_c"),
        ),
    }
)
