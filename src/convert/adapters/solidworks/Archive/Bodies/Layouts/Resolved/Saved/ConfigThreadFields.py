from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# threaded entities are grouped by two stored keys before their identities follow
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
                BodyValue=(
                    NativeField("Scalar", "key", "i32"),
                    NativeField(
                        "Array",
                        "members",
                        "i32",
                        BodyValue=(
                            NativeField("Scalar", "key", "i32"),
                            NativeField(
                                "Array",
                                "instances",
                                "u32",
                                BodyValue=(
                                    NativeField("Scalar", "key", "i32"),
                                    NativeField(
                                        "Node", "holder", "moCThreadInstRefEntHolder_c"
                                    ),
                                ),
                                CountValue="instance_count",
                            ),
                        ),
                        CountValue="member_count",
                        ModeValue="Positive",
                    ),
                ),
                CountValue="group_count",
                ModeValue="Positive",
            ),
            NativeField("Scalar", "fb0", "u32"),
            NativeField("Scalar", "f98", "i32"),
        ),
    }
)
