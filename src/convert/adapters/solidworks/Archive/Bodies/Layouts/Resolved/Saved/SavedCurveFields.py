from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# projected curves need their target faces wires and direction kept beside carried bodies
KSavedCurveFields = MappingProxyType(
    {
        "moRefCurve_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f868", "suObArray"),
            NativeField("Embed", "f828", "mo_loadBodyFromArchive"),
            NativeField("Embed", "f950", "suObList"),
            NativeField("Scalar", "wire_id", "i32"),
            NativeField("Scalar", "f884", "i32"),
            NativeField("Scalar", "f888", "i32"),
            NativeField("Scalar", "f880", "i32"),
            NativeField("Embed", "f890", "su_CDWordArray"),
            NativeField(
                "Branch",
                "f880",
                BodyValue=(NativeField("Embed", "f8b0", "su_CDWordArray"),),
                OtherValue=(
                    NativeField(
                        "Branch",
                        "f868",
                        BodyValue=(NativeField("Embed", "f8d0", "rf.suObArray"),),
                        OtherValue=(NativeField("Node", "f8f0", "moCompRefPlane_c"),),
                        ModeValue="Items",
                    ),
                ),
                ModeValue="BitsEqual",
                MaskValue=2,
                CompareValue=2,
            ),
            NativeField("Embed", "f8f8", "su_CDWordArray"),
            NativeField("Embed", "f918", "su_CDWordArray"),
            NativeField("Scalar", "f938", "i32"),
            NativeField("Scalar", "f860", "u16"),
            NativeField("Scalar", "f940", "i32"),
            NativeField(
                "Array",
                "wires",
                "u16",
                BodyValue=(
                    NativeField("Embed", "body", "mo_loadBodyFromArchive"),
                    NativeField("Embed", "attributes", "suObList"),
                ),
                CountValue="wire_count",
            ),
            NativeField("Scalar", "f93c", "i32"),
            NativeField("Node", "f870"),
            NativeField("Node", "f858", "moDirectionSpec_c"),
            NativeField("Node", "f878", "moCurveRef_w"),
        ),
        "moWireEdgeIdRep_c": (
            NativeField("Base", "er.FUN_4bba8790"),
            NativeField("Scalar", "f38", "i32"),
        ),
        "suObArray": (NativeField("Base", "rf.suObArray"),),
    }
)
