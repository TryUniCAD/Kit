from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineIndex import LineIndex
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# a radial size owns one arc handle and leaves its second handle at the empty slot marker
def ReadArcSlot(NodeValue: ArchiveNode, Dimension: NativeDimension) -> int:
    Fields = NodeValue.FieldsValue
    Handle = RequireNative(Fields.get("h1"), "sgArcHandle")
    Empty = RequireNative(Fields.get("h2"), "sgEntHandle")
    ParamNode = RequireNative(Fields.get("f28"), "moLengthParameter_c")
    if (
        Handle.StartOffset != Dimension.operands[0].offset
        or Empty.FieldsValue.get("idx") != 0x777F
        or Empty.FieldsValue.get("f18") != -2
        or ParamNode.StartOffset is None
        or ParamNode.EndOffset is None
        or Dimension.native_offset is None
        or not ParamNode.StartOffset < Dimension.native_offset < ParamNode.EndOffset
        or ParamNode.FieldsValue.get("f58") != Dimension.native_value
    ):
        raise ValueError("the radial size does not own the selected operand")
    return LineIndex(Handle.FieldsValue, "idx", "f18", 0x777F)


# the operand code is a class tag of one save so only its decoded handle can select the arc
def BindArcSize(
    Dimension: NativeDimension,
    Markers: Sequence[NativeMarker],
    SizesValue: Sequence[ArchiveNode],
    TableRows: Sequence[Mapping[str, object]],
) -> NativeDimension:
    if (
        Dimension.kind not in {"diameter", "radius"}
        or Dimension.CircleOffset is not None
        or Dimension.native_offset is None
        or len(Dimension.operands) != 1
    ):
        return Dimension
    Owners = [
        NodeValue
        for NodeValue in SizesValue
        if NodeValue.StartOffset is not None
        and NodeValue.EndOffset is not None
        and NodeValue.StartOffset < Dimension.native_offset < NodeValue.EndOffset
    ]
    if len(Owners) != 1:
        return Dimension
    try:
        SlotIndex = ReadArcSlot(Owners[0], Dimension)
        if SlotIndex >= len(TableRows):
            return Dimension
        ArcValue = NativeRecord(TableRows[SlotIndex].get("arc"))
    except (TypeError, ValueError):
        return Dimension
    Matches = [
        Marker
        for Marker in Markers
        if Marker.object_index == ArcValue.get("f0c")
        and Marker.endpoint_indices == (ArcValue.get("fc8_s"), ArcValue.get("fcc_s"))
    ]
    if len(Matches) != 1:
        return Dimension
    return Replace(Dimension, CircleOffset=Matches[0].offset)
