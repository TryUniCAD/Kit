from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# configuration folders use a shorter record than their saved feature stream counterparts
KConfigFolderFields = MappingProxyType(
    {
        "moFtrFolder_c": (
            NativeField("Base", "moFolder_c"),
            NativeField("Node", "f388"),
            NativeField("Scalar", "f37c", "i32"),
            NativeField("Scalar", "f394", "i32"),
            NativeField("Scalar", "f39c", "i32"),
        ),
        "moMateReferenceGroupFolder_c": (
            NativeField("Base", "moFolder_c"),
            NativeField("Node", "f388"),
            NativeField("Scalar", "f37c", "i32"),
            NativeField("Scalar", "f394", "i32"),
            NativeField("Scalar", "f39c", "i32"),
        ),
        "moPosGroupFolder_c": (
            NativeField("Base", "moModelFeature_c"),
            NativeField("Text", "f388"),
            NativeField("Scalar", "n", "u16"),
            NativeField("Scalar", "slot0", "u16"),
            NativeField("Scalar", "slot1", "u16"),
            NativeField("Scalar", "slot2", "u16"),
            NativeField("Scalar", "slot3", "u16"),
            NativeField("Scalar", "slot4", "u16"),
            NativeField("Scalar", "slot5", "u16"),
            NativeField(
                "Array",
                "refs",
                "Count",
                BodyValue=(NativeField("Node", "o"),),
                CountValue="m",
            ),
            NativeField("Scalar", "a", "i32"),
            NativeField("Scalar", "b", "i32"),
            NativeField("Scalar", "flag0", "u8"),
            NativeField("Scalar", "flag1", "u8"),
            NativeField("Scalar", "flag2", "u8"),
            NativeField("Scalar", "flag3", "u8"),
        ),
    }
)
