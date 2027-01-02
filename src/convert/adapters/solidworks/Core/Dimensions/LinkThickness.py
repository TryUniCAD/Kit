from dataclasses import replace as Replace
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.Dimensions.ReadFinishDim import IsFinishDisplay
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar

# the shared sheet thickness keeps this one name in every feature that shows it
KThicknessName = "Thickness"

# a new length class followed by its inline node name starts the configuration record
KLinkedLead = (
    b"\xff\xff\x01\x00\x13\x00moLengthParameter_c\x04\x80\xff\xfe\xff\x09"
    + KThicknessName.encode("utf-16le")
)

# node flags and an empty text separate the linked name from its metre value
KLinkedNode = (
    b"\x00" * 7 + b"\x40" + b"\xff" * 4 + b"\x01\x00\x00\x00\xff\xfe\xff" + b"\x00" * 3
)


# the configuration owns one thickness value that sheet metal features only reference
def ReadThickness(ConfigData: bytes) -> NativeScalar | None:
    Start = ConfigData.find(KLinkedLead)
    NodeOffset = Start + len(KLinkedLead)
    ValueOffset = NodeOffset + len(KLinkedNode)
    if (
        Start < 0
        or ConfigData.find(KLinkedLead, Start + 1) >= 0
        or ConfigData[NodeOffset:ValueOffset] != KLinkedNode
        or ConfigData[ValueOffset + 8 : ValueOffset + 9] != b"\x00"
    ):
        return None
    return NativeScalar(
        name=KThicknessName,
        name_offset=NodeOffset - 2 * len(KThicknessName),
        value_offset=ValueOffset,
        value=UnpackFrom("<d", ConfigData, ValueOffset)[0],
        object_id=None,
        role="native",
        operands=(),
    )


# a feature record without its own thickness scalar takes the exact linked configuration value
def LinkThickness(
    Dimension: NativeDimension,
    ConfigData: bytes,
    ConfigStream: str,
    Display: LinearDisplay,
) -> NativeDimension:
    Scalar = ReadThickness(ConfigData)
    if (
        Scalar is None
        or not 0 < Scalar.value < 1e6
        or not IsFinishDisplay(Dimension, Scalar, Display)
    ):
        return Dimension
    return Replace(
        Dimension,
        value_mm=Scalar.value * 1000,
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        native_stream=ConfigStream,
        inch_display_value=None,
    )
