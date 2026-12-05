from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRef import (
    CheckPrismRef,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the parent must resolve through its real local component alias rather than a coincident plane
def ReadOffsetOwner(
    Geometry: ArchiveNode, RootValue: ArchiveNode, Features: Mapping[int, ArchiveNode]
) -> ArchiveNode:
    Wrapper = NativeRecord(Geometry.FieldsValue.get("f90"))
    if any(
        Wrapper.get(FieldName) != Value
        for FieldName, Value in (
            ("f0c", 0),
            ("has_f10", 0),
            ("has_f18", 0),
            ("f20", 0),
            ("f30", 0),
            ("f34", 0),
            ("f38", -1),
            ("f50", 0),
            ("f60", None),
            ("f68", 1),
            ("f6c", 0),
            ("f70", 19000),
            ("f74", -12345),
            ("f78", -12345),
            ("f7c", -12345),
            ("f98", 0),
        )
    ):
        raise ValueError("offset parent wrapper has unqualified branch state")
    Reference = RequireNative(Wrapper.get("f58"), "moCompRefPlane_c")
    CheckPrismRef(Reference)
    Component = RequireNative(Reference.FieldsValue.get("f58"), "moUnitComponent_c")
    Identity = NativeRecord(Reference.FieldsValue.get("ff0")).get("f00")
    if (
        Component.FieldsValue.get("owner") is not RootValue
        or Component.FieldsValue.get("has_ext") != 0
        or type(Identity) is not int
        or Identity not in Features
        or Reference.FieldsValue.get("f100") != 3
        or Reference.FieldsValue.get("ff8") is not None
    ):
        raise ValueError("offset parent lacks its actual local principal root")
    return RequireNative(Features[Identity], "moRefPlane_c")
