from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# a stored sheet carries its kernel body and the attribute list that names its faces
KSheetBody = (
    NativeField("Embed", "body", "mo_loadBodyFromArchive"),
    NativeField("Embed", "attributes", "suObList"),
)

# reference surfaces own their sheets while each surface tool adds its driving inputs
KSheetFields = MappingProxyType(
    {
        "moEdgeSurfIdKeeper_c": (NativeField("Embed", "f48", "rf.suObArray"),),
        "moExtruRefSurfIdKeeper_c": (),
        "moExtruRefSurface_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Node", "f808", "moEndSpec_c"),
            NativeField("Scalar", "f818", "i32"),
            NativeField("Node", "f810", "moOrderedFaceArray_c"),
            NativeField("Scalar", "f81c", "i32"),
            NativeField("Scalar", "f820", "i32"),
            NativeField("Embed", "f828", "rf.suObArray"),
        ),
        "moCircleRef_w": (
            NativeField("Base", "moGeneralCurveRef_w"),
            NativeField("Embed", "f100", "mgPoint_c.restore"),
            NativeField("Embed", "f118", "mgVector_c.restore"),
            NativeField("Scalar", "f130", "f64"),
            NativeField("Scalar", "f138", "i32"),
            NativeField("Scalar", "circle_state", "u16"),
            NativeField(
                "Branch",
                "circle_state",
                BodyValue=(NativeField("Fail", "circle reference axis override"),),
                ModeValue="Nonzero",
            ),
        ),
        "moConstSurfRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58"),
            *KRefWrapperTailFields,
            NativeField("Scalar", "fb0", "u32"),
            NativeField("Scalar", "has_sheet", "i32"),
            NativeField(
                "Branch",
                "has_sheet",
                BodyValue=KSheetBody,
                ModeValue="Nonzero",
            ),
        ),
        "moExtendRefSurfaceData_c": (
            NativeField("Embed", "f30", "suObList"),
            NativeField("Embed", "fc0", "suObList"),
            NativeField("Embed", "f78", "suObList"),
            NativeField("Scalar", "f08", "i32"),
            NativeField("Scalar", "f0c", "i32"),
            NativeField(
                "Branch",
                "f0c",
                BodyValue=(NativeField("Node", "f28", "moDisplayDistanceDim_c"),),
                ModeValue="Equals",
                MaskValue=0,
            ),
            NativeField(
                "Branch",
                "f0c",
                BodyValue=(NativeField("Node", "f20", "moRefWrapper_c"),),
                ModeValue="Equals",
                MaskValue=1,
            ),
            NativeField(
                "Branch",
                "f0c",
                BodyValue=(NativeField("Node", "f18", "moRefWrapper_c"),),
                ModeValue="Equals",
                MaskValue=2,
            ),
            NativeField("Scalar", "f10", "i32"),
        ),
        "moExtendRefSurfIdKeeper_c": (),
        "moExtendRefSurface_c": (
            NativeField("Base", "moRefSurface_c"),
            NativeField("Node", "f7b8", "moExtendRefSurfaceData_c"),
        ),
        "moGeneralCurveRef_w": (
            *KAnchorContext,
            NativeField("Node", "f58", "moCompEdge_c"),
            *KRefWrapperTailFields,
            NativeField("Scalar", "u", "f64"),
            NativeField("Scalar", "v", "f64"),
            NativeField("Scalar", "has_body", "u8"),
            NativeField(
                "Branch",
                "has_body",
                BodyValue=(NativeField("Embed", "body", "mo_loadBodyFromArchive"),),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "fd0", "u32"),
            NativeField("Scalar", "fd4", "i32"),
            NativeField("Node", "fe0", "moContourChooser_c"),
            NativeField("Node", "fd8", "moCompSketchEntHandle_c"),
            NativeField("Node", "fe8", "moContourChooser_c"),
        ),
        "moOffsetRefSurfIdKeeper_c": (),
        "moOffsetRefSurface_c": (
            NativeField("Base", "moRefSurface_c"),
            NativeField("Node", "f7d0", "moOffsetSurfData_c"),
        ),
        "moOffsetSurfData_c": (
            NativeField("Embed", "f08", "suObArray.serializePtr"),
            NativeField("Node", "f10", "moDisplayDistanceDim_c"),
            NativeField("Scalar", "f18", "i32"),
        ),
        "moOrderedFaceArray_c": (
            NativeField("Embed", "f08", "rf.suObArray"),
            NativeField(
                "Array",
                "f48",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "u32"),),
                CountValue="n48",
                ModeValue="Positive",
            ),
            NativeField(
                "Repeat",
                "f28",
                BodyValue=(NativeField("Embed", "faces", "rf.suObArray"),),
                CountValue="n48",
                ModeValue="Positive",
            ),
            NativeField("Embed", "f68", "rf.suObArray"),
            NativeField(
                "Array",
                "fa8",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "u32"),),
                CountValue="na8",
                ModeValue="Positive",
            ),
            NativeField(
                "Repeat",
                "f88",
                BodyValue=(NativeField("Embed", "faces", "rf.suObArray"),),
                CountValue="na8",
                ModeValue="Positive",
            ),
        ),
        "moPlanarSurfIdKeeper_c": (
            NativeField("Embed", "f08", "rf.suObArray"),
            NativeField("Embed", "f48", "rf.suObArray"),
            NativeField("Scalar", "f90", "u32"),
            NativeField(
                "Array",
                "f88",
                "Count",
                BodyValue=(
                    NativeField("Embed", "faces", "rf.suObArray"),
                    NativeField(
                        "Array",
                        "ids",
                        "u16",
                        BodyValue=(NativeField("Scalar", "v", "u32"),),
                        CountValue="n",
                    ),
                ),
                CountValue="n88",
            ),
        ),
        "moPlanarSurface_c": (
            NativeField("Base", "moRefSurface_c"),
            NativeField("Embed", "f7b8", "rf.suObArray"),
            NativeField("Scalar", "f7c0", "i32"),
        ),
        "moRadiateRefSurface_c": (
            NativeField("Base", "moRefSurface_c"),
            NativeField("Embed", "f7b8", "moRadiateRefSurface_c.f7b8"),
            NativeField("Embed", "f7c0", "moEdgeSurfIdKeeper_c"),
        ),
        "moRadiateRefSurface_c.f7b8": (
            NativeField("Node", "f30", "moDisplayDistanceDim_c"),
            NativeField("Scalar", "f38", "i32"),
            NativeField("Scalar", "f40", "i32"),
            NativeField("Scalar", "f3c", "i32"),
            NativeField("Scalar", "f48", "f64"),
            NativeField("Node", "f28", "moDirectionSpec_c"),
            NativeField("Embed", "f08", "rf.suObArray"),
        ),
        "moRefSurface_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Scalar", "shared", "i32"),
            NativeField("Scalar", "n710", "i32"),
            NativeField(
                "Branch",
                "shared",
                BodyValue=(
                    NativeField(
                        "Branch",
                        "n710",
                        BodyValue=(
                            NativeField(
                                "Fail", "reference surface body stored outside it"
                            ),
                        ),
                        ModeValue="Nonzero",
                    ),
                ),
                ModeValue="Nonzero",
            ),
            NativeField(
                "Repeat",
                "f710",
                BodyValue=KSheetBody,
                CountValue="n710",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "has_f748", "i32"),
            NativeField(
                "Branch",
                "has_f748",
                BodyValue=KSheetBody,
                ModeValue="Nonzero",
            ),
            NativeField(
                "Array",
                "f750",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "i32"),),
                CountValue="n750",
                ModeValue="Positive",
            ),
        ),
        "moRuledSrfFromEdgeData_c": (
            NativeField("Node", "f08"),
            NativeField("Embed", "f30", "rf.suObArray"),
            NativeField("Embed", "ff0", "su_CWordArray"),
            NativeField("Embed", "f50", "rf.suObArray"),
            NativeField("Node", "f18", "moDisplayDistanceDim_c"),
            NativeField("Node", "f20", "moDisplayAngularDim_c"),
            NativeField("Scalar", "f90", "f64"),
            NativeField("Scalar", "f98", "i32"),
            NativeField("Scalar", "f9c", "i32"),
            NativeField("Scalar", "fa0", "i32"),
            NativeField("Scalar", "fa8", "i32"),
            NativeField("Node", "fe8", "moDirectionSpec_c"),
            NativeField("Scalar", "fb0", "f64"),
            NativeField("Scalar", "fb8", "i32"),
            NativeField("Embed", "fc0", "mgVector_c.restore"),
            NativeField("Scalar", "fd8", "i32"),
        ),
        "moRuledSrfFromEdge_c": (
            NativeField("Base", "moRefSurface_c"),
            NativeField("Embed", "f7c0", "rf.suObArray"),
            NativeField("Embed", "f7e0", "moRuledSrfFromEdgeData_c"),
        ),
        "moThicken_c": (
            NativeField("Base", "moBodyFeature_c"),
            NativeField("Scalar", "f818", "f64"),
            NativeField("Scalar", "f820", "i32"),
            NativeField("Scalar", "f824", "i32"),
            NativeField("Node", "f810", "suObList"),
            NativeField("Scalar", "f828", "i32"),
            NativeField("Node", "f808", "moDisplayDim_c"),
            NativeField("Scalar", "f82c", "i32"),
            NativeField("Scalar", "f830", "i32"),
            NativeField("Node", "f838", "moDirectionSpec_c"),
        ),
        "moVertDim_c": (
            NativeField("Node", "f08", "moDisplayDim_c"),
            NativeField("Node", "f10", "moCompVertex_c"),
            NativeField("Scalar", "f28", "u8"),
            NativeField("Node", "f18", "moDisplayDim_c"),
            NativeField("Node", "f20", "moDisplayDim_c"),
        ),
        "su_CWordArray": (
            NativeField(
                "Array",
                "items",
                "Count",
                BodyValue=(NativeField("Scalar", "v", "u16"),),
                CountValue="n",
            ),
        ),
    }
)
