from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffDrivers import (
    CheckOffDrive,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# a reversed local blind end on one stock cannot also use a body chooser or a second depth
def ReadPocketCut(
    Linked: NativeLink, Profile: ArchiveNode, Cutter: ArchiveNode
) -> ExtrudeOwner:
    Fields = RequireNative(Cutter, "moICE_c").FieldsValue
    Parents = ReadParents(Cutter)
    Limit = RequireNative(Fields.get("f818"), "moEndSpec_c")
    LimitFields = Limit.FieldsValue
    Start = RequireNative(LimitFields.get("f140"), "moFromEndSpec_c")
    if (
        len(Parents) != 1
        or Parents[0] is not Profile
        or FieldInt(Fields, "f810") != 1
        or any(
            FieldInt(Fields, Field) != 0
            for Field in ("f544", "has_f528", "has_f530", "has_f548", "has_f4c0")
        )
        or Fields.get("f538") is not None
        or FieldInt(Start.FieldsValue, "t") != 0
        or FieldInt(LimitFields, "f08") != 1
        or FieldInt(LimitFields, "f0c") != 0
        or FieldInt(LimitFields, "f8c") != 1
        or any(LimitFields.get(Field) is not None for Field in ("f20", "fc8", "fd0"))
    ):
        raise ValueError(
            "pocket requires a single blind cut starting at its own sketch"
        )
    Depth = ReadDepthOwner(
        Linked, RequireNative(LimitFields.get("f18"), "moDisplayDistanceDim_c")
    )
    CheckOffDrive(Depth, NativeNodeId(Cutter) + 1)
    return ExtrudeOwner(Cutter, Profile, Parents, Limit, Depth, True)
