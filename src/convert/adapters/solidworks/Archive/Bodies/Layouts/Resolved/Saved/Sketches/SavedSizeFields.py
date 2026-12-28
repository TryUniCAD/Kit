from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# angle dimensions keep operands that straight distances do not store
KSavedSizeFields = MappingProxyType(
    {
        "sgAnglDim": (NativeField("Base", "sk.sgValG2Dim.Serialize"),),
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
    }
)
