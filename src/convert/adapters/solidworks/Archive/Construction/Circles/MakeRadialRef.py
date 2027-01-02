from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.Circles.NeedCircle import (
    NeedCircle,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.MakeLocalRef import (
    MakeLocalRef,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# radial display ownership uses the actual local sketch and its value group index
def MakeRadialRef(GraphValue: ProfileGraph, DimensionValue: ArchiveNode) -> ArchiveNode:
    return MakeRadialGroup(GraphValue, (DimensionValue,), 0)


# presentation order is independent of the driving value slot for sketches with two circles
def MakeRadialGroup(
    GraphValue: ProfileGraph, Values: tuple[ArchiveNode, ...], IndexValue: int
) -> ArchiveNode:
    if type(CastValue(object, IndexValue)) is not int or not 0 <= IndexValue < len(
        Values
    ):
        raise ValueError("radial reference requires an allocated value slot")
    DimensionValue = Values[IndexValue]
    SketchValue = NeedCircle(GraphValue).SketchValue
    if (
        DimensionValue.ClassValue != RuntimeClass("sgCircleDim", 1)
        or DimensionValue.FieldsValue.get("_sketch") is not SketchValue
    ):
        raise ValueError("radial reference requires its actual local circle dimension")
    FieldsValue = MakeLocalRef(19000)
    FieldsValue.update(
        {
            "owner": GraphValue.ProfileValue,
            "_values": Values,
            "has_f120": 0,
            "has_f128": 0,
            "f130": None,
            "f138": None,
            "f140": None,
            "f148": None,
            "f150": 0,
            "fe8": None,
            "f100": None,
            "f154": -1,
            "f118": 0,
            "ff0": SketchValue,
            "ff8": IndexValue,
        }
    )
    return ArchiveNode(RuntimeClass("moSkDimHandleRadial_c", 1), FieldsValue)
