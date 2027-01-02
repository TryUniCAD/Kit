from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadPrincAxis import (
    ReadPrincAxis,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# equal sketch coordinates do not establish that both extrusions start on the same principal datum
def ReadJoinPlane(
    PartValue: ArchiveNode, Features: Mapping[int, ArchiveNode], Profile: ArchiveNode
) -> ArchiveNode:
    Frame = ReadPrismFrame(Profile, PartValue, Features)
    if ReadPrincAxis(Frame) != "z":
        raise ValueError("joined rectangle requires a canonical front support")
    Reference = RequireNative(Profile.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
    PlaneId = FieldInt(NativeRecord(Reference.FieldsValue.get("ff0")), "f00")
    return RequireNative(Features.get(PlaneId), "moRefPlane_c")
