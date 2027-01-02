from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the instance count is the only unsigned count in the holder record
KInstanceRows = NativeField(
    "Array",
    "instances",
    "u32",
    BodyValue=(
        NativeField("Scalar", "key", "i32"),
        NativeField("Node", "holder", "moCThreadInstRefEntHolder_c"),
    ),
    CountValue="instance_count",
)

# each group stores its members under a second key before their instances follow
KMemberRows = NativeField(
    "Array",
    "members",
    "i32",
    BodyValue=(NativeField("Scalar", "key", "i32"), KInstanceRows),
    CountValue="member_count",
    ModeValue="Positive",
)

# an instance holder repeats the whole base record before its own four integers
KThreadHolderFields = MappingProxyType(
    {
        "moCThreadInstRefEntHolder_c": (
            NativeField("Base", "moCThreadRefEntHolder_c"),
            NativeField("Scalar", "fc0", "i32"),
            NativeField("Scalar", "fc4", "i32"),
            NativeField("Scalar", "fc8", "i32"),
            NativeField("Scalar", "fcc", "i32"),
        ),
        "moCThreadRefEntHolder_c": (
            NativeField("Scalar", "f90", "i32"),
            NativeField("Node", "f40"),
            NativeField("Node", "f50"),
            NativeField(
                "Array",
                "groups",
                "i32",
                BodyValue=(NativeField("Scalar", "key", "i32"), KMemberRows),
                CountValue="group_count",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "fb0", "u32"),
            NativeField("Scalar", "f98", "i32"),
        ),
    }
)
