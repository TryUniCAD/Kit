from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the axis mode is signed in the loader so values with the top bit set carry no axis point
KCylinderAxis = (
    NativeField("Scalar", "axis_mode", "u16"),
    NativeField(
        "Branch",
        "axis_mode",
        BodyValue=(NativeField("Embed", "axis_direction", "mgVector_c.restore"),),
        ModeValue="Nonzero",
    ),
    NativeField(
        "Branch",
        "axis_mode",
        BodyValue=(NativeField("Embed", "axis_point", "mgPoint_c.restore"),),
        ModeValue="Expression",
        ExpressionValue=(
            "And",
            (
                "compare",
                ("GtE",),
                ("lookup", ("scope",), ("literal", "axis_mode")),
                ("literal", 2),
            ),
            (
                "compare",
                ("Lt",),
                ("lookup", ("scope",), ("literal", "axis_mode")),
                ("literal", 32768),
            ),
        ),
    ),
)

# a cylinder reference names its face and stores the axis that the loader reads after the wrapper
KCylinderRefFields = (
    *KAnchorContext,
    NativeField("Node", "f58", "moCompFace_c"),
    NativeField(
        "Branch",
        "",
        BodyValue=(NativeField("Fail", "cylinder reference without a component face"),),
        ModeValue="Expression",
        ExpressionValue=(
            "compare",
            ("NotEq",),
            ("class_of", ("lookup", ("scope",), ("literal", "f58"))),
            ("literal", "moCompFace_c"),
        ),
    ),
    *KRefWrapperTailFields,
    NativeField("Scalar", "fb0", "f64"),
    NativeField("Scalar", "fb8", "f64"),
    NativeField("Scalar", "fc0", "f64"),
    NativeField("Scalar", "fc8", "f64"),
    NativeField("Embed", "fd0", "mgPoint_c.restore"),
    NativeField("Embed", "fe8", "mgVector_c.restore"),
    NativeField("Scalar", "f100", "f64"),
    *KCylinderAxis,
)

# thread placement repeats a transform an identity and a flag for each stored instance
KThreadPlacements = (
    NativeField(
        "Repeat",
        "transforms",
        BodyValue=(NativeField("Embed", "transform", "mgXform_c.restore"),),
        CountValue="instance_count",
        ModeValue="Positive",
    ),
    NativeField(
        "Repeat",
        "instance_ids",
        BodyValue=(NativeField("Node", "instance_id", "moCThreadInstanceId_c"),),
        CountValue="instance_count",
        ModeValue="Positive",
    ),
    NativeField(
        "Repeat",
        "instance_flags",
        BodyValue=(NativeField("Scalar", "flag", "i32"),),
        CountValue="instance_count",
        ModeValue="Positive",
    ),
    NativeField("Embed", "f178", "mgVector_c.restore"),
)

# the placement block is absent when the record stores no instance
KThreadInstances = (
    NativeField("Scalar", "instance_count", "i32"),
    NativeField(
        "Branch",
        "instance_count",
        BodyValue=KThreadPlacements,
        ModeValue="Nonzero",
    ),
)

# cosmetic threads keep their cylinder edge sizes and cached display apart from solid features
KSavedThreadFields = MappingProxyType(
    {
        "ThreeDdiameterDim_c": (NativeField("Base", "moFeatureDim_c.FUN_4c833f00"),),
        "mgCone_c.restore": (
            NativeField("Scalar", "f08", "f64"),
            NativeField("Scalar", "f10", "f64"),
            NativeField("Scalar", "f18", "f64"),
            NativeField("Scalar", "f20", "f64"),
            NativeField("Scalar", "f28", "f64"),
            NativeField("Scalar", "f30", "f64"),
            NativeField("Scalar", "radius", "f64"),
            NativeField("Scalar", "f48", "f64"),
        ),
        "moCThreadCacheData_c": (
            NativeField(
                "Repeat",
                "corners",
                BodyValue=(NativeField("Embed", "p", "mgPoint_c.restore"),),
                ModeValue="Fixed",
                MaskValue=10,
            ),
            NativeField(
                "Array",
                "points",
                "i32",
                BodyValue=(NativeField("Embed", "p", "mgPoint_c.restore"),),
                CountValue="ff8",
                ModeValue="Positive",
            ),
        ),
        "moCThreadData_c": (
            NativeField("Scalar", "f08", "i32"),
            NativeField("Scalar", "f0c", "i32"),
            NativeField("Scalar", "f10", "i32"),
            NativeField("Scalar", "f14", "u8"),
            NativeField("Scalar", "f18", "f64"),
            NativeField("Scalar", "f20", "f64"),
            NativeField("Scalar", "f28", "f64"),
            NativeField("Scalar", "f30", "i32"),
            NativeField("Scalar", "f38", "f64"),
            NativeField("Embed", "f68", "mgPoint_c.restore"),
            NativeField("Embed", "f70", "mgPoint_c.restore"),
            NativeField("Embed", "f78", "mgPoint_c.restore"),
            NativeField("Embed", "ff8", "mgCone_c.restore"),
            NativeField("Scalar", "f100", "i32"),
            NativeField("Scalar", "f180", "i32"),
            NativeField("Scalar", "f48", "f64"),
            NativeField("Scalar", "f58", "f64"),
            NativeField("Scalar", "f50", "f64"),
            NativeField("Scalar", "f60", "f64"),
            NativeField("Scalar", "f108", "i32"),
            *KThreadInstances,
            NativeField(
                "Array",
                "caches",
                "i32",
                BodyValue=(NativeField("Node", "cache", "moCThreadCacheData_c"),),
                CountValue="cache_count",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "f10c", "i32"),
            NativeField("Scalar", "f1c8", "f64"),
            NativeField(
                "Branch",
                "f10c",
                BodyValue=(
                    NativeField("Scalar", "f1d0", "f64"),
                    NativeField("Scalar", "f1d8", "f64"),
                ),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "has_f120", "u8"),
            NativeField(
                "Branch",
                "has_f120",
                BodyValue=(NativeField("Embed", "f120", "mgPoint_c.restore"),),
                ModeValue="Equals",
                MaskValue=1,
            ),
            NativeField("Scalar", "f128", "f64"),
            NativeField("Text", "f190"),
            NativeField("Scalar", "f1a0", "i32"),
            NativeField("Text", "f1a8"),
            NativeField("Scalar", "f1b0", "i32"),
            NativeField("Text", "f1b8"),
            NativeField("Scalar", "f1c0", "i32"),
            NativeField("Text", "f198"),
            NativeField("Scalar", "f2d0", "f64"),
            NativeField("Embed", "f80", "mgPoint_c.operator>>"),
            NativeField("Scalar", "f118", "i32"),
            NativeField(
                "Branch",
                "f118",
                BodyValue=(
                    NativeField("Scalar", "later_f1d0", "f64"),
                    NativeField("Scalar", "later_f1d8", "f64"),
                ),
                ModeValue="Nonzero",
            ),
        ),
        "moCThreadInstanceId_c": (NativeField("Embed", "f08", "rf.suObArray"),),
        "moCosmeticThread_c": (
            NativeField(
                "Branch",
                "conditions",
                BodyValue=(
                    NativeField("Fail", "cosmetic thread alternate archive conditions"),
                ),
                ModeValue="Context",
            ),
            NativeField("Base", "moModelFeature_c"),
            NativeField("Node", "f370", "moCylinderRef_w"),
            NativeField("Node", "f378", "moCompEdge_c"),
            NativeField("Node", "f6a8", "moCThreadData_c"),
            NativeField("Text", "f3b8"),
            NativeField("Node", "f3c0", "moDisplayDistanceDim_c"),
            NativeField("Node", "f3c8", "moDisplayRadialDim_c"),
            NativeField("Scalar", "cache_valid", "i32"),
            NativeField("Node", "f390", "moSurfaceRef_w"),
            NativeField("Scalar", "f368", "i32"),
            NativeField("Scalar", "f420", "i32"),
            NativeField("Scalar", "f424", "i32"),
            NativeField(
                "Array",
                "f5a8",
                "i32",
                BodyValue=(NativeField("Scalar", "v", "i32"),),
                CountValue="n5a8",
                ModeValue="Positive",
            ),
            NativeField("Node", "f3a0", "moRefWrapper_c"),
            NativeField("Scalar", "f3a8", "f64"),
            NativeField("Node", "f470", "moCompFeature_c"),
            NativeField("Node", "f388", "moCompEdge_c"),
            NativeField("Node", "f398", "moSurfaceRef_w"),
            NativeField("Scalar", "f380", "i32"),
            NativeField("Scalar", "f42c", "i32"),
            NativeField("Scalar", "f6a1", "i32"),
            NativeField("Scalar", "f6a2", "i32"),
        ),
        "moCylinderRef_w": KCylinderRefFields,
    }
)
