from collections.abc import Mapping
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
from convert.adapters.solidworks.Core.TypedResolved.Lines.IsLineState import IsLineState
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffDrivers import (
    CheckOffDrive,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the centre fix must belong to this circle and no extra group can control the same sketch
def CheckToolFix(Groups: Mapping[str, object]) -> None:
    if any(
        not IsLineState(Value)
        for Field, Value in Groups.items()
        if Field not in ("ng1", "val_g1", "nlog1", "log_g1", "f118")
    ):
        raise ValueError("pocket sketch contains unrelated dimension groups")
    (FixedRow,) = ReadDimRows(Groups, "nlog1", "log_g1")
    Fixed = NativeRecord(FixedRow.get("d"))
    CheckDimBase(Fixed)
    if (
        Fixed.get("f80") != 17
        or Fixed.get("f50") != -1
        or Fixed.get("f28") is not None
        or ReadDimHandle(Fixed.get("h1"), "sgPointHandle") != 0
    ):
        raise ValueError("pocket driving relation requires a fixed local centre")


# a free circle has no relation while a driven circle requires one centre fix and one local radial display
def ReadToolDrive(
    Profile: ArchiveNode, Sketch: ArchiveNode, Linked: NativeLink
) -> NativeDimension | None:
    Groups = NativeRecord(Sketch.FieldsValue.get("dims"))
    if IsLineState(Groups):
        return None
    CheckToolFix(Groups)
    (ValueRow,) = ReadDimRows(Groups, "ng1", "val_g1")
    Dimension = RequireNative(ValueRow.get("d"), "sgCircleDim")
    Fields = Dimension.FieldsValue
    CheckDimBase(Fields)
    ArcHandle = RequireNative(Fields.get("h1"), "sgArcHandle")
    Empty = RequireNative(Fields.get("h2"), "sgEntHandle")
    CodeValue = FieldInt(Fields, "f80")
    if (
        CodeValue not in (3, 15)
        or Fields.get("fa0") != 0
        or ReadDimHandle(ArcHandle, "sgArcHandle") != 0
        or Empty.FieldsValue.get("idx") != 0x777F
        or Empty.FieldsValue.get("f18") != -2
        or Empty.FieldsValue.get("f1c") != -1
        or Empty.FieldsValue.get("f08") != 0
    ):
        raise ValueError("pocket dimension requires a single local circle operand")
    DisplayList = RequireNative(Groups.get("f118"), "suObList")
    (DisplayRow,) = ReadDimRows(DisplayList.FieldsValue, "n", "items")
    Display = RequireNative(DisplayRow.get("o"), "moDisplayRadialDim_c")
    (HandleRow,) = ReadDimRows(Display.FieldsValue, "n850", "f850")
    Handle = RequireNative(HandleRow.get("o"), "moSkDimHandleRadial_c")
    Parameter = RequireNative(Fields.get("f28"), "moLengthParameter_c")
    Scalar = RequireScalar(Parameter.FieldsValue.get("f58"))
    if (
        Handle.FieldsValue.get("ff0") is not Sketch
        or Handle.FieldsValue.get("ff8") != 0
        or Display.FieldsValue.get("f950") != Scalar
        or Scalar < 1e-14
    ):
        raise ValueError("pocket display disagrees with its live radial dimension")
    Length = RequireScalar(Scalar / 0.001)
    Driver = NativeDimension(
        ReadNativeName(Parameter),
        Length,
        "diameter" if CodeValue == 15 else "radius",
        f"{Length:.17g}mm",
        native_value=Scalar,
        native_role="driving",
        TypedOwner={
            **NativeNodeSpan(Linked, Parameter),
            "value_field": "f58",
            "dimension_id": FieldInt(Fields, "f50"),
            "dimension_index": Dimension.IndexValue,
            "handle_index": Handle.IndexValue,
            "display_index": Display.IndexValue,
            "arc_handle_index": ArcHandle.IndexValue,
            "slot": "pd_f80.dims.val_g1[0].d.f28",
        },
    )
    CheckOffDrive(
        DepthOwner(Parameter, Dimension, Handle, Display, Driver),
        NativeNodeId(Profile) + 1,
    )
    return Driver
