from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the loader reads the taper size only when its angle exceeds this magnitude in either direction
KTaperLimit = 1e-6

# both limit checks read the same stored angle
KTaperValue = ("lookup", ("scope",), ("literal", "taper_angle"))

# pitch height turns and angles share one block whose variable form is refused until it is measured
KHelixSizes = (
    NativeField("Scalar", "size_00", "i32"),
    NativeField("Scalar", "size_04", "i32"),
    NativeField("Scalar", "size_10", "f64"),
    NativeField("Scalar", "size_18", "f64"),
    NativeField("Scalar", "size_20", "f64"),
    NativeField("Scalar", "taper_angle", "f64"),
    NativeField("Scalar", "size_30", "f64"),
    NativeField("Scalar", "size_38", "f64"),
    NativeField("Scalar", "size_40", "i32"),
    NativeField("Scalar", "size_44", "i32"),
    NativeField("Scalar", "size_48", "f64"),
    NativeField("Scalar", "size_50", "f64"),
    NativeField("Scalar", "size_58", "f64"),
    NativeField("Scalar", "variable_pitch", "u8"),
    NativeField(
        "Branch",
        "variable_pitch",
        BodyValue=(NativeField("Fail", "helix with variable pitch"),),
        ModeValue="Nonzero",
    ),
)

# a helix keeps its carried wire and its sizes apart from projected curves
KHelixFields = MappingProxyType(
    {
        "moHelix_c": (
            NativeField("Base", "moReferenceCurve_c"),
            NativeField("Scalar", "f780", "i32"),
            NativeField("Scalar", "f788", "f64"),
            *KHelixSizes,
            NativeField("Node", "f798"),
            NativeField("Node", "f7a0"),
            NativeField("Node", "f7a8"),
            NativeField(
                "Branch",
                "",
                BodyValue=(NativeField("Node", "f7b0"),),
                ModeValue="Expression",
                ExpressionValue=(
                    "Or",
                    ("compare", ("Gt",), KTaperValue, ("literal", KTaperLimit)),
                    ("compare", ("Lt",), KTaperValue, ("literal", -KTaperLimit)),
                ),
            ),
            NativeField("Scalar", "f7d0", "i32"),
            NativeField("Node", "f7b8"),
            NativeField("Scalar", "variable_sizes", "u8"),
            NativeField(
                "Branch",
                "variable_sizes",
                BodyValue=(NativeField("Fail", "helix with variable pitch sizes"),),
                ModeValue="Equals",
                MaskValue=1,
            ),
        ),
        "moReferenceCurve_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Embed", "f718", "mo_loadBodyFromArchive"),
            NativeField("Scalar", "wire_id", "i32"),
            NativeField("Embed", "f730", "suObList"),
        ),
    }
)
