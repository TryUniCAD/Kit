from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# a sketch slot must keep its axis sides and caps linked to the sketch entities
KSavedSlotFields = MappingProxyType(
    {
        "sgSlot_c": (
            NativeField("Base", "sk.sg2DEnt.FUN_4c583460"),
            NativeField("Scalar", "type", "i32"),
            NativeField("Scalar", "length_type", "i32"),
            NativeField("Node", "axis", "sgEntHandle"),
            NativeField("Node", "axis_point", "sgEntHandle"),
            NativeField("Node", "side_first", "sgEntHandle"),
            NativeField("Node", "side_second", "sgEntHandle"),
            NativeField("Node", "cap_first", "sgEntHandle"),
            NativeField("Node", "cap_second", "sgEntHandle"),
        ),
    }
)
