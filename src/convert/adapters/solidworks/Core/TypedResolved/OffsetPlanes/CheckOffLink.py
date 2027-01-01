from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRef import (
    CheckPrismRef,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# matching coordinates alone cannot establish which earlier plane a local sketch selected
def CheckOffLink(
    Reference: object, RootValue: ArchiveNode, PlaneValue: ArchiveNode, AxisCode: int
) -> None:
    Selection = RequireNative(Reference, "moCompRefPlane_c")
    CheckPrismRef(Selection)
    Fields = Selection.FieldsValue
    Component = RequireNative(Fields.get("f58"), "moUnitComponent_c")
    if (
        Component.FieldsValue.get("owner") is not RootValue
        or Component.FieldsValue.get("has_ext") != 0
        or Fields.get("ff0") != {"f00": NativeNodeId(PlaneValue), "f08": 2592000}
        or Fields.get("ff8") is not None
        or Fields.get("f100") != AxisCode
    ):
        raise ValueError("offset plane selection has another local component or datum")
