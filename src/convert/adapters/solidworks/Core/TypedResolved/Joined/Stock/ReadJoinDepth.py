from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# each driver measures a full blind distance from its own sketch on the common plane
def ReadJoinDepth(
    Linked: NativeLink, Profile: ArchiveNode, Feature: ArchiveNode
) -> DepthOwner:
    if ReadParents(Feature) != (Profile,):
        raise ValueError("joined boss does not own its resolved profile")
    Fields = RequireNative(Feature.FieldsValue.get("f818"), "moEndSpec_c").FieldsValue
    Start = RequireNative(Fields.get("f140"), "moFromEndSpec_c")
    if FieldInt(Start.FieldsValue, "t") != 0 or tuple(
        FieldInt(Fields, Field) for Field in ("f08", "f0c", "f10", "f88", "f8c", "f128")
    ) != (1, 0, 0, 0, 0, 1):
        raise ValueError(
            "joined bosses require forward blind distances from the sketch plane"
        )
    Driver = ReadDepthOwner(Linked, RequireNative(Fields.get("f18")))
    if Driver.DepthValue.name != "D1":
        raise ValueError("joined boss requires its own D1 parameter")
    return Driver
