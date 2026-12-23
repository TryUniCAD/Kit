from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the live distance belongs to one local dimension handle rather than its display cache or name
def ReadOffsetParam(
    Geometry: ArchiveNode,
) -> tuple[ArchiveNode, ArchiveNode, ArchiveNode]:
    Display = RequireNative(Geometry.FieldsValue.get("f98"), "moDisplayDistanceDim_c")
    HandleRows = NativeRows(Display.FieldsValue.get("f850"))
    if len(HandleRows) != 1 or Display.FieldsValue.get("n850") != 1:
        raise ValueError("offset distance requires exactly one actual handle")
    Handle = RequireNative(HandleRows[0].get("o"), "moFeatureDimHandle_c")
    if any(
        Handle.FieldsValue.get(FieldName) != Value
        for FieldName, Value in (
            ("f18", 0),
            ("f1c", 0),
            ("f20", 0),
            ("f30", 0),
            ("f34", 0),
            ("f48", 0),
            ("f4c", 19000),
            ("f58", None),
            ("f68", 0),
            ("f70", 0),
            ("f84", 0),
            ("f90", -1),
            ("f94", -1),
            ("f98", -1),
            ("f9c", -1),
            ("fa0", 0),
            ("fe8", None),
            ("f100", None),
            ("has_fb0", 0),
            ("has_fb8", 0),
            ("has_fc0", 0),
            ("has_fc8", 0),
            ("has_fd0", 0),
        )
    ):
        raise ValueError("offset handle has external or alternate ownership")
    Dimension = RequireNative(
        Handle.FieldsValue.get("ff0"), "ParallelPlaneDistanceDim_c"
    )
    Parameter = RequireNative(Dimension.FieldsValue.get("f28"), "moLengthParameter_c")
    DimensionId = Dimension.FieldsValue.get("f50")
    if (
        any(
            Dimension.FieldsValue.get(FieldName) != Value
            for FieldName, Value in (
                ("f30", 0),
                ("f48", None),
                ("f54", 0),
                ("f5c", 0),
                ("f60", None),
                ("f68", 0),
            )
        )
        or type(DimensionId) is not int
        or DimensionId <= 0
        or Parameter.FieldsValue.get("f48") is not None
        or Parameter.FieldsValue.get("f68") != 0
        or RequireScalar(Parameter.FieldsValue.get("f58")) <= 0
    ):
        raise ValueError("offset distance lacks its proven positive driving parameter")
    return Dimension, Parameter, Display
