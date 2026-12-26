from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.UnitFields import (
    KUnitFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the sweep choices sit inside the feature so their names carry the offset of that block
KTwistType = ("lookup", ("scope",), ("literal", "f820_278"))

# the loader treats both constant twist choices as owners of the two saved angle dimensions
KTwistLinked = (
    "Or",
    ("compare", ("Eq",), KTwistType, ("literal", 8)),
    ("compare", ("Eq",), KTwistType, ("literal", 9)),
)

# profile paths and guides come before the choices that decide which later links exist
KSweepChoices = (
    NativeField("Embed", "f820_2c0", "rf.suObArray"),
    NativeField("Embed", "f820_2e0", "rf.suObArray"),
    NativeField("Embed", "f820_300", "rf.suObArray"),
    NativeField("Scalar", "f820_270", "u8"),
    NativeField("Scalar", "f820_274", "u8"),
    NativeField("Scalar", "f820_278", "i32"),
    NativeField("Scalar", "f820_70", "f64"),
    NativeField("Scalar", "f820_2ac", "u8"),
    NativeField("Scalar", "f820_2b0", "u8"),
    NativeField("Scalar", "f820_7c", "i32"),
    NativeField("Scalar", "f820_80", "i32"),
    NativeField(
        "Branch",
        "f820_7c",
        BodyValue=(NativeField("Node", "f820_88", "moDirectionSpec_c"),),
        ModeValue="Equals",
        MaskValue=2,
    ),
    NativeField(
        "Branch",
        "f820_80",
        BodyValue=(NativeField("Node", "f820_90", "moDirectionSpec_c"),),
        ModeValue="Equals",
        MaskValue=2,
    ),
)

# scope thin wall and end sizes follow the path choices in the same embedded block
KSweepSizes = (
    NativeField("Embed", "f820_98", "suObList"),
    NativeField("Embed", "f820_e0", "suObList"),
    NativeField("Scalar", "f820_230", "i32"),
    NativeField("Scalar", "f820_78", "u8"),
    NativeField("Scalar", "f820_234", "u8"),
    NativeField("Scalar", "f820_238", "f64"),
    NativeField("Scalar", "f820_240", "f64"),
    NativeField("Scalar", "f820_248", "i32"),
    NativeField("Scalar", "f820_24c", "i32"),
    NativeField("Scalar", "f820_2b4", "i32"),
    NativeField("Scalar", "f820_280", "f64"),
    NativeField("Scalar", "f820_288", "f64"),
    NativeField("Scalar", "f820_290", "i32"),
    NativeField("Scalar", "f820_27c", "u8"),
    NativeField("Scalar", "f820_2a8", "u8"),
    NativeField("Scalar", "f820_258", "i32"),
    NativeField("Scalar", "f820_260", "f64"),
    NativeField("Node", "f820_298", "moTwistDataForBiDirectionalSweep_c"),
    NativeField("Node", "f820_2a0", "moEndPointRef_w"),
    NativeField("Scalar", "f820_2b8", "u8"),
    NativeField("Embed", "f820_320", "rf.suObArray"),
    NativeField("Embed", "f820_340", "rf.suObArray"),
    NativeField("Scalar", "f820_3b0", "i32"),
)

# sweeps keep their path choices apart from the dimensions that those choices own
KSweepFields = MappingProxyType(
    {
        "moAngleUserUnits_c": KUnitFields["moAngleUserUnits_c"],
        "moCompProfile_c": (NativeField("Base", "moCompFeature_c"),),
        "moContact_c": (
            NativeField("Embed", "f50", "rf.suObArray"),
            NativeField("Scalar", "f90", "f64"),
            NativeField("Scalar", "f98", "i32"),
            NativeField("Node", "fa0", "moDisplayAngularDim_c"),
            NativeField("Scalar", "fa8", "f64"),
            NativeField("Scalar", "fb0", "i32"),
            NativeField("Scalar", "fb8", "i32"),
            NativeField("Scalar", "fc8", "i32"),
            NativeField("Scalar", "fcc", "i32"),
            NativeField("Node", "fe0", "moLoftSynchRef_c"),
            NativeField("Scalar", "f40", "i32"),
            NativeField("Scalar", "f44", "i32"),
            NativeField("Scalar", "f48", "i32"),
            NativeField("Scalar", "fc0", "f64"),
        ),
        "moEndPointRef_w": (
            NativeField("Base", "moPointRef_w"),
            NativeField("Scalar", "ff0", "f64"),
            NativeField("Scalar", "ff8", "i32"),
        ),
        "moSweep_c": (
            NativeField("Base", "moBodyFeature_c"),
            *KSweepChoices,
            *KSweepSizes,
            NativeField("Scalar", "fc0c", "i32"),
            NativeField("Scalar", "fc10", "u8"),
            NativeField("Scalar", "fc14", "u8"),
            NativeField("Scalar", "fc18", "u8"),
            NativeField("Scalar", "fc1c", "u8"),
            NativeField("Scalar", "f80c", "u8"),
            NativeField(
                "Branch",
                "f820_234",
                BodyValue=(
                    NativeField("Node", "fbd8", "moDisplayDim_c"),
                    NativeField(
                        "Branch",
                        "f820_248",
                        BodyValue=(NativeField("Node", "fbe0", "moDisplayDim_c"),),
                        ModeValue="Equals",
                        MaskValue=3,
                    ),
                ),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "fc20", "u8"),
            NativeField("Scalar", "fc24", "u8"),
            NativeField(
                "Branch",
                "",
                BodyValue=(
                    NativeField("Node", "fbe8", "moDisplayAngularDim_c"),
                    NativeField("Node", "fbf0", "moDisplayAngularDim_c"),
                ),
                ModeValue="Expression",
                ExpressionValue=KTwistLinked,
            ),
            NativeField(
                "Branch",
                "f820_258",
                BodyValue=(NativeField("Node", "fbf8", "moDisplayRadialDim_c"),),
                ModeValue="Nonzero",
            ),
        ),
        "moSweepCut_c": (NativeField("Base", "moSweep_c"),),
        "moSweepSideSurfIdRep_c": (
            NativeField("Base", "er.FUN_4bba41f0.FUN_4bbabca0"),
        ),
        "moTwistDataForBiDirectionalSweep_c": (
            NativeField("Scalar", "f08", "u8"),
            NativeField("Scalar", "f10", "f64"),
            NativeField("Scalar", "f18", "f64"),
        ),
        "moUserUnits_c.Serialize": KUnitFields["moUserUnits_c.Serialize"],
        "moWireContact_c": (
            NativeField("Base", "moContact_c"),
            NativeField("Node", "fe8"),
        ),
    }
)
