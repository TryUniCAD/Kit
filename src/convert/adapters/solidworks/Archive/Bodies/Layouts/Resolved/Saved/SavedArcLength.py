from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# an arc length dimension measures one arc between its two linked end points
KSavedArcLength = MappingProxyType(
    {
        "moDisplayArcLengthDim_c": (
            NativeField("Base", "moDisplayDim_c.FUN_4c82c3d0"),
            NativeField("Scalar", "flip", "u16"),
            NativeField("Scalar", "updated", "u16"),
            NativeField("Scalar", "intern_angle", "u8"),
            NativeField("Embed", "dir0", "mgVector_c.restore"),
            NativeField("Embed", "dir1", "mgVector_c.restore"),
            NativeField("Scalar", "g0", "f64"),
            NativeField("Scalar", "g1", "f64"),
            NativeField("Scalar", "g2", "f64"),
            NativeField("Scalar", "g3", "f64"),
            NativeField("Scalar", "mask", "i32"),
            NativeField("Scalar", "auto_leader", "u16"),
            NativeField("Scalar", "leader", "u16"),
            NativeField("Scalar", "feature_dim", "u16"),
        ),
        "moSkDimHandleValG3ArcLength_c": (
            NativeField("Base", "moSkDimHandle_c.Serialize"),
        ),
        "sgArcLenDist": (
            NativeField("Base", "sk.sgValDim.FUN_4c59ea80"),
            NativeField("Node", "h1", "sgEntHandle"),
            NativeField("Node", "h2", "sgEntHandle"),
            NativeField("Node", "h3", "sgEntHandle"),
            NativeField("Scalar", "quadrant", "u16"),
        ),
    }
)
