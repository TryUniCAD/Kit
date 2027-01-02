from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# blended faces keep their picked chains and setback corners ahead of the face pairs
KFilletFaces = (
    NativeField("Scalar", "f734", "i32"),
    NativeField("Node", "f8b8", "moCompEdge_c"),
    NativeField("Scalar", "n890", "i32"),
    NativeField(
        "Repeat",
        "f890",
        BodyValue=(NativeField("Embed", "body", "mo_loadBodyFromArchive"),),
        CountValue="n890",
        ModeValue="Positive",
    ),
    NativeField("Scalar", "n9b8", "i32"),
    NativeField(
        "Repeat",
        "f9b8",
        BodyValue=(
            NativeField("Node", "face", "moCompFace_c"),
            NativeField("Node", "edge", "moCompEdge_c"),
        ),
        CountValue="n9b8",
        ModeValue="Positive",
    ),
)

# the remaining blend words follow the face pairs in one unbroken run
KFilletLimits = (
    NativeField("Embed", "f9e8", "suObList"),
    NativeField("Scalar", "na30", "i32"),
    NativeField(
        "Repeat",
        "fa30",
        BodyValue=(
            NativeField("Node", "face", "moCompFace_c"),
            NativeField(
                "Array",
                "ids",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "i32"),),
                CountValue="n",
                ModeValue="Positive",
            ),
        ),
        CountValue="na30",
        ModeValue="Positive",
    ),
    NativeField("Scalar", "fb00", "i32"),
    NativeField("Scalar", "f8c8", "i32"),
    NativeField("Scalar", "f8cc", "i32"),
    NativeField("Scalar", "f8d0", "i32"),
)

# one record serves edge fillets and face blends and the chamfers that hold a face width
KFilletFields = MappingProxyType(
    {
        "Fillet_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Embed", "f820", "moFilletSIdKeeper_c"),
            NativeField("Embed", "f828", "moFaceFilletSIdKeeper_c"),
            NativeField("Node", "f848", "suObList"),
            NativeField("Node", "f850", "suObList"),
            NativeField("Node", "f858", "suObList"),
            NativeField("Node", "f860", "suObList"),
            NativeField("Node", "f878", "suObList"),
            NativeField("Embed", "f8e0", "suObArray.serializePtr"),
            NativeField("Embed", "f8f8", "rf.suObArray"),
            NativeField("Node", "f880", "suObList"),
            NativeField("Node", "f830", "moDisplayDim_c"),
            NativeField("Node", "f868", "suObList"),
            NativeField("Scalar", "f808", "u8"),
            NativeField("Node", "f870", "suObList"),
            NativeField("Scalar", "f81c", "u8"),
            NativeField("Scalar", "f8e8", "i32"),
            NativeField("Scalar", "f930", "u8"),
            NativeField("Node", "f888", "moPointRef_w"),
            NativeField("Scalar", "f8dc", "u8"),
            NativeField("Scalar", "f8d8", "u8"),
            NativeField("Scalar", "f938", "u16"),
            NativeField("Scalar", "f940", "i32"),
            NativeField("Scalar", "f934", "u8"),
            NativeField("Scalar", "f918", "i32"),
            NativeField("Scalar", "f920", "f64"),
            NativeField("Scalar", "f928", "f64"),
            NativeField("Scalar", "f93c", "u8"),
            NativeField("Scalar", "f944", "u8"),
            NativeField("Scalar", "f948", "u8"),
            NativeField("Scalar", "has_f810", "i32"),
            NativeField(
                "Branch",
                "has_f810",
                BodyValue=(NativeField("Node", "f810", "moFeatureRefWrapper_c"),),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "has_faces", "i32"),
            NativeField(
                "Branch",
                "has_faces",
                BodyValue=(*KFilletFaces, *KFilletLimits),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "fb98", "i32"),
            NativeField("Scalar", "nbf0", "i32"),
            NativeField(
                "Repeat",
                "fbf0",
                BodyValue=(
                    NativeField("Scalar", "f00", "i32"),
                    NativeField("Scalar", "f04", "i32"),
                    NativeField("Scalar", "f08", "f64"),
                    NativeField("Node", "edge", "moCompEdge_c"),
                ),
                CountValue="nbf0",
                ModeValue="Positive",
            ),
            NativeField("Embed", "fc20", "su_CDWordArray"),
            NativeField("Node", "f838", "moDisplayDim_c"),
            NativeField("Node", "f840", "moDisplayDim_c"),
            NativeField("Scalar", "f94c", "u8"),
            NativeField("Scalar", "f8ec", "i32"),
            NativeField("Scalar", "f8f0", "i32"),
            NativeField("Scalar", "fc48", "u8"),
            NativeField("Node", "fc40", "suObList"),
        ),
        "edgeParamsObject_c": (
            NativeField("Base", "edgeRadiusObject_c"),
            NativeField("Node", "f28", "moDisplayDim_c"),
            NativeField("Node", "f30", "moDisplayDim_c"),
        ),
        "edgeRadiusObject_c": (
            NativeField("Node", "f08", "moDisplayDim_c"),
            NativeField("Node", "f10", "moCompEdge_c"),
            NativeField("Scalar", "f20", "i32"),
        ),
        "faceRadiusObject_c": (
            NativeField("Node", "f08", "moDisplayDim_c"),
            NativeField("Node", "f10", "moCompFace_c"),
        ),
        "moFaceBlendItemPair_c": (
            NativeField("Node", "f08", "moFaceBlendItem_c"),
            NativeField("Node", "f10", "moFaceBlendItem_c"),
        ),
        "moFaceBlendItem_c": (
            NativeField("Node", "f08", "moFaceRef_c"),
            NativeField("Node", "f10", "moEdgeRef_c"),
            NativeField("Scalar", "has_f18", "u8"),
            NativeField(
                "Branch",
                "has_f18",
                BodyValue=(NativeField("Embed", "f18", "mgPoint_c.restore"),),
                ModeValue="Nonzero",
            ),
        ),
        "moFaceFilletSIdKeeper_c": (
            NativeField("Embed", "f18", "mo_dynSurfIdArr"),
            NativeField("Embed", "fe0", "rf.suObArray"),
        ),
        "moFilletSIdKeeper_c": (
            NativeField("Embed", "f18", "mo_dynSurfIdArr"),
            NativeField("Embed", "ff0", "rf.suObArray"),
        ),
    }
)
