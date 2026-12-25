from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.DimensionFields import (
    KDimensionFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedDimFields import (
    KSavedDimFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# angle and arc length sizes keep operands that straight distances do not store
KSavedSizeFields = MappingProxyType(
    {
        "moDisplayArcLengthDim_c": (
            *KDimensionFields["moDisplayAngularDim_c"],
            NativeField("Scalar", "f1020", "u16"),
            NativeField("Scalar", "f1024", "u16"),
            NativeField("Scalar", "f1028", "u16"),
        ),
        "moSkDimHandleValG3ArcLength_c": KSavedDimFields["moSkDimHandleValG2_c"],
        "sgAnglDim": (NativeField("Base", "sk.sgValG2Dim.Serialize"),),
        "sgArcLenDist": (NativeField("Base", "sk.sgValG3Dim.Serialize"),),
        "sk.sgLogG3Dim.Serialize": (
            NativeField("Base", "sk.sgLogDim.Serialize"),
            NativeField("Node", "h1", "sgEntHandle"),
            NativeField("Node", "h2", "sgEntHandle"),
            NativeField("Node", "h3", "sgEntHandle"),
            NativeField("Node", "ext1", "sgEntHandle"),
            NativeField("Node", "ext2", "sgEntHandle"),
            NativeField("Node", "ext3", "sgEntHandle"),
        ),
        "sk.sgValG2Dim.Serialize": (
            NativeField("Base", "sk.sgValDim.FUN_4c59ea80"),
            NativeField("Node", "h1", "sgEntHandle"),
            NativeField("Node", "h2", "sgEntHandle"),
            NativeField("Scalar", "f180", "u16"),
            NativeField("Scalar", "f184", "u16"),
            NativeField("Scalar", "f1b8", "u16"),
            NativeField("Scalar", "f1bc", "u16"),
            NativeField("Node", "plane", "sg3DPlaneHandle"),
            NativeField("Embed", "dir", "mgVector_c.restore"),
        ),
        "sk.sgValG3Dim.Serialize": (
            NativeField("Base", "sk.sgValDim.FUN_4c59ea80"),
            NativeField("Node", "h1", "sgEntHandle"),
            NativeField("Node", "h2", "sgEntHandle"),
            NativeField("Node", "h3", "sgEntHandle"),
            NativeField("Scalar", "f1a8", "u16"),
        ),
    }
)
