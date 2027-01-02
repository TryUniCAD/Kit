from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import (
    ReadRows,
    RequireRecord,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt


# the radial display must use its actual local sketch and value group before selecting its native dimension subtype
def RequireRadial(HandleValue: ArchiveNode, TextKind: int) -> ArchiveNode:
    FieldsValue = HandleValue.FieldsValue
    OwnerValue = ArchiveNode.RequireNode(FieldsValue.get("owner"))
    SketchValue = ArchiveNode.RequireNode(FieldsValue.get("ff0"))
    GroupValue = FieldsValue.get("_values")
    Values = CastValue(tuple[object, ...], GroupValue)
    IndexValue = FieldInt(FieldsValue, "ff8")
    if (
        HandleValue.ClassValue != RuntimeClass("moSkDimHandleRadial_c", 1)
        or OwnerValue.ClassValue != RuntimeClass("moProfileFeature_c", 1)
        or SketchValue.ClassValue != RuntimeClass("sgSketch", 1)
        or OwnerValue.FieldsValue.get("pd_f80") is not SketchValue
        or FieldInt(OwnerValue.FieldsValue, "f2b0") != 19000
        or type(GroupValue) is not tuple
        or len(Values) not in (1, 2)
        or not 0 <= IndexValue < len(Values)
    ):
        raise ValueError("radial display requires an indexed local circle value group")
    if len(Values) == 2:
        CheckRadialPair(OwnerValue, SketchValue, Values)
    Dimension = ArchiveNode.RequireNode(Values[IndexValue])
    Parameter = ArchiveNode.RequireNode(Dimension.FieldsValue.get("f28"))
    ExpectedKind = {3: 20, 15: 17}.get(FieldInt(Dimension.FieldsValue, "f80"))
    if (
        Dimension.ClassValue != RuntimeClass("sgCircleDim", 1)
        or Dimension.FieldsValue.get("_sketch") is not SketchValue
        or Dimension.FieldsValue.get("owner") is not OwnerValue
        or Parameter.ClassValue != RuntimeClass("moLengthParameter_c", 1)
        or Parameter.FieldsValue.get("owner") is not OwnerValue
        or type(CastValue(object, TextKind)) is not int
        or TextKind != ExpectedKind
    ):
        raise ValueError(
            "radial display lost its driving parameter or native text subtype"
        )
    return OwnerValue


# both local radius handles must target the registered value rows and their respective sketch arcs
def CheckRadialPair(
    OwnerValue: ArchiveNode, SketchValue: ArchiveNode, Values: tuple[object, ...]
) -> None:
    Curves = ReadRows(SketchValue.FieldsValue.get("arcs"))
    Dimensions = RequireRecord(SketchValue.FieldsValue.get("dims"))
    RowsValue = ReadRows(Dimensions.get("val_g1"))
    if (
        len(Curves) != 2
        or len(RowsValue) != 2
        or FieldInt(Dimensions, "ng1") != 2
        or Curves[0].get("arc") is Curves[1].get("arc")
    ):
        raise ValueError("paired radii require two distinct registered arcs and values")
    Parameters: set[ArchiveNode] = set()
    for SlotValue, EntryValue in enumerate(Values):
        Dimension = ArchiveNode.RequireNode(EntryValue)
        Fields = Dimension.FieldsValue
        Parameter = ArchiveNode.RequireNode(Fields.get("f28"))
        Handle = ArchiveNode.RequireNode(Fields.get("h1"))
        ArcValue = ArchiveNode.RequireNode(Handle.FieldsValue.get("_arc"))
        if (
            Dimension.ClassValue != RuntimeClass("sgCircleDim", 1)
            or Fields.get("_sketch") is not SketchValue
            or Fields.get("owner") is not OwnerValue
            or RowsValue[SlotValue].get("d") is not Dimension
            or FieldInt(Fields, "f80") != 3
            or Parameter.ClassValue != RuntimeClass("moLengthParameter_c", 1)
            or Parameter.FieldsValue.get("owner") is not OwnerValue
            or Parameter in Parameters
            or Handle.ClassValue != RuntimeClass("sgArcHandle", 1)
            or Handle.FieldsValue.get("_sketch") is not SketchValue
            or FieldInt(Handle.FieldsValue, "idx") != SlotValue
            or FieldInt(Handle.FieldsValue, "f18") != SlotValue
            or Curves[SlotValue].get("arc") is not ArcValue.FieldsValue
        ):
            raise ValueError("paired radius lost its driver or local arc")
        Parameters.add(Parameter)
