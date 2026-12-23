from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Thin.WallOwner import WallOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# wall identity and live values must be established before stale display data can be interpreted
def ReadWallOwner(Display: ArchiveNode, SlotValue: str) -> WallOwner:
    Display = RequireNative(Display, "moDisplayDistanceDim_c")
    Handles = NativeRows(Display.FieldsValue.get("f850"))
    if len(Handles) != 1 or SlotValue not in ("f868.f08", "f868.f10"):
        raise ValueError("thin wall display has an ambiguous control")
    Handle = RequireNative(Handles[0].get("o"), "moFeatureDimHandle_c")
    if (
        Handle.FieldsValue.get("fe8") is not None
        or Handle.FieldsValue.get("f100") is not None
    ):
        raise ValueError("thin wall control is not local")
    Dimension = RequireNative(
        Handle.FieldsValue.get("ff0"), "ParallelPlaneDistanceDim_c"
    )
    Parameter = RequireNative(Dimension.FieldsValue.get("f28"), "moLengthParameter_c")
    if Dimension.FieldsValue.get("f68") != 0 or Parameter.FieldsValue.get("f68") != 0:
        raise ValueError("thin wall control has an unqualified role or value override")
    NativeId = Dimension.FieldsValue.get("f50")
    if type(NativeId) is not int or NativeId < 0:
        raise ValueError("thin wall control lacks a persistent dimension identity")
    Value = RequireScalar(Parameter.FieldsValue.get("f58"))
    Cached = RequireScalar(Display.FieldsValue.get("fad0"))
    if Value < 0 or (SlotValue == "f868.f08" and (Value <= 0 or Value != Cached)):
        raise ValueError("thin wall control has invalid live or primary cached values")
    return WallOwner(
        Display, Handle, Dimension, Parameter, Value * 1000, Cached, SlotValue
    )
