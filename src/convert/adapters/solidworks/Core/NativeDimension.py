from collections.abc import Mapping
from dataclasses import dataclass as Dataclass

from convert.adapters.solidworks.Core.NativeOperand import NativeOperand

# semantic length roles share the same native metre encoding and display rounding
KLinearKinds = frozenset(
    {
        "length",
        "radius",
        "diameter",
        "offset",
        "height",
        "depth",
        "second_length",
        "thickness",
        "spacing",
        "distance",
    }
)


# dimension display text and binary measurements must retain separate provenance
@Dataclass(frozen=True, slots=True)
class NativeDimension:
    name: str
    value_mm: float | None
    kind: str
    source_text: str
    native_value: float | None = None
    native_offset: int | None = None
    native_role: str | None = None
    operands: tuple[NativeOperand, ...] = ()
    inch_display_value: float | None = None
    native_stream: str | None = None
    TypedOwner: Mapping[str, object] | None = None
    SegmentIndices: tuple[int, int] | None = None
    AxisClass: str | None = None
    CircleOffset: int | None = None
    LineOffset: int | None = None
    DriverSize: float | None = None
    LinePairOffsets: tuple[int, ...] | None = None
    Supplementary: bool = False
