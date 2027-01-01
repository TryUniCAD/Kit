from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireNode,
    RequireRecord,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName


# the same part component must lead to the selected native plane and its matching reference kind
def CheckPlaneLink(
    Wrapper: object, Owner: ArchiveNode, Plane: ArchiveNode, RefKind: int
) -> None:
    Reference = RequireNode(Wrapper, "moCompRefPlane_c")
    Fields = Reference.FieldsValue
    Component = RequireNode(Fields["f58"], "moUnitComponent_c")
    assert Component.FieldsValue["owner"] is Owner
    assert FieldInt(RequireRecord(Fields["ff0"]), "f00") == NativeNodeId(Plane)
    assert FieldInt(Fields, "f100") == RefKind


# the display chain is serialized forward while construction retains additional owner pointers
def CheckPlaneDrive(Plane: ArchiveNode, Distance: float, Created: bool) -> None:
    PlaneData = RequireNode(Plane.FieldsValue["f6f8"], "moFaceRefPlnData_c")
    Display = RequireNode(PlaneData.FieldsValue["f98"], "moDisplayDistanceDim_c")
    (Entry,) = NativeRows(Display.FieldsValue["f850"])
    Handle = RequireNode(Entry["o"], "moFeatureDimHandle_c")
    Dimension = RequireNode(Handle.FieldsValue["ff0"], "ParallelPlaneDistanceDim_c")
    Driver = RequireNode(Dimension.FieldsValue["f28"], "moLengthParameter_c")
    assert FieldInt(Dimension.FieldsValue, "f50") + 1 == NativeNodeId(Plane)
    assert ReadNativeName(Driver) == "D1"
    assert Driver.FieldsValue["f58"] == Distance
    for Current in (Display, Handle, Dimension, Driver):
        if Created:
            assert Current.FieldsValue["owner"] is Plane
        else:
            assert "owner" not in Current.FieldsValue
