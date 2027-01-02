from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.CheckDimBase import (
    CheckDimBase,
)
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.ReadDimHandle import (
    ReadDimHandle,
)
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.ReadDimRows import (
    ReadDimRows,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the radius belongs to a sketch value group and the display must select that very group
def ReadOffRadial(LinkValue: NativeLink, SketchValue: ArchiveNode) -> DepthOwner:
    Groups = NativeRecord(SketchValue.FieldsValue.get("dims"))
    (ValueRow,) = ReadDimRows(Groups, "ng1", "val_g1")
    Dimension = RequireNative(ValueRow.get("d"), "sgCircleDim")
    Fields = Dimension.FieldsValue
    CheckDimBase(Fields)
    ArcHandle = RequireNative(Fields.get("h1"), "sgArcHandle")
    Empty = RequireNative(Fields.get("h2"), "sgEntHandle")
    if (
        Fields.get("f80") != 3
        or Fields.get("fa0") != 0
        or ReadDimHandle(ArcHandle, "sgArcHandle") != 0
        or Empty.FieldsValue.get("idx") != 0x777F
        or Empty.FieldsValue.get("f18") != -2
    ):
        raise ValueError("offset sketch requires a sole local radial operand")
    DisplayList = RequireNative(Groups.get("f118"), "suObList")
    (DisplayRow,) = ReadDimRows(DisplayList.FieldsValue, "n", "items")
    Display = RequireNative(DisplayRow.get("o"), "moDisplayRadialDim_c")
    (HandleRow,) = ReadDimRows(Display.FieldsValue, "n850", "f850")
    Handle = RequireNative(HandleRow.get("o"), "moSkDimHandleRadial_c")
    Parameter = RequireNative(Fields.get("f28"), "moLengthParameter_c")
    Radius = RequireScalar(Parameter.FieldsValue.get("f58"))
    if (
        Handle.FieldsValue.get("ff0") is not SketchValue
        or Handle.FieldsValue.get("ff8") != 0
        or Display.FieldsValue.get("f950") != Radius
        or Radius < 1e-14
    ):
        raise ValueError("offset radial display disagrees with its live sketch value")
    Length = RequireScalar(Radius / 0.001)
    Driver = NativeDimension(
        ReadNativeName(Parameter),
        Length,
        "radius",
        f"{Length:.17g}mm",
        native_value=Radius,
        native_role="driving",
        TypedOwner={
            **NativeNodeSpan(LinkValue, Parameter),
            "value_field": "f58",
            "dimension_id": FieldInt(Fields, "f50"),
            "dimension_index": Dimension.IndexValue,
            "handle_index": Handle.IndexValue,
            "display_index": Display.IndexValue,
            "arc_handle_index": ArcHandle.IndexValue,
            "slot": "pd_f80.dims.val_g1[0].d.f28",
        },
    )
    return DepthOwner(Parameter, Dimension, Handle, Display, Driver)
