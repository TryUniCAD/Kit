from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# splits keep their cutting tools apart from the body choices and saved body names
KSplitFields = MappingProxyType(
    {
        "moEmboss_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f8d8", "moProfileFeature_c"),
            NativeField("Scalar", "f910", "i32"),
            NativeField("Scalar", "f908", "f64"),
            NativeField("Scalar", "f900", "i32"),
            NativeField("Node", "f920", "moProfileFeature_c"),
            NativeField("Node", "f928", "moDirectionSpec_c"),
            NativeField("Node", "f930", "moDisplayDim_c"),
            NativeField("Scalar", "f938", "i32"),
            NativeField("Scalar", "f93c", "i32"),
            NativeField("Embed", "f940", "suObArray.serializePtr"),
            NativeField("Scalar", "n8e0", "i32"),
            NativeField(
                "Repeat",
                "f8e0",
                BodyValue=(NativeField("Node", "face", "moCompFace_c"),),
                CountValue="n8e0",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "f904", "i32"),
            NativeField("Scalar", "f9d0", "i32"),
            NativeField("Scalar", "f9d4", "i32"),
        ),
        "moSplit_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Embed", "f870", "moSplit_c.f870"),
            NativeField("Embed", "f878", "moBodyChooser_c"),
            NativeField("Embed", "f810", "rf.suObArray"),
            NativeField("Scalar", "f918", "i32"),
            NativeField("Embed", "f870_fc0", "su_CDWordArray"),
            NativeField("Scalar", "f80c", "i32"),
            NativeField("Embed", "f830", "rf.suObArray"),
            NativeField("Scalar", "n9b0", "i32"),
            NativeField(
                "Repeat",
                "f9b0",
                BodyValue=(
                    NativeField("Scalar", "key", "i32"),
                    NativeField("Scalar", "value", "i32"),
                ),
                CountValue="n9b0",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "f924", "i32"),
            NativeField("Embed", "f870_f78", "rf.suObArray"),
            NativeField("Scalar", "f870_f160", "i32"),
            NativeField("Scalar", "f92c", "i32"),
            NativeField("Scalar", "f928", "i32"),
            NativeField("Scalar", "f930", "i32"),
            NativeField("Scalar", "f920", "i32"),
            NativeField("Scalar", "f91c", "i32"),
            NativeField("Scalar", "f9e0", "i32"),
            NativeField("Scalar", "fa28", "i32"),
        ),
        "moSplit_c.f870": (
            NativeField("Embed", "f20", "rf.suObArray"),
            NativeField("Embed", "f48", "rf.suObArray"),
            NativeField("Node", "f18", "moProfileFeature_c"),
            NativeField("Node", "f40", "moDirectionSpec_c"),
            NativeField("Scalar", "f10", "u32"),
        ),
    }
)
