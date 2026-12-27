from math import isfinite as IsFinite
from struct import Struct, error as StructError
from typing import NamedTuple

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Archive import ReadTag
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import (
    NativeFeature,
    NativeModel,
    NativeOperation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative

# the serialized end specification starts with its direction reference mode words and end codes
KEndHead = Struct("<HiiiHii")


# the generator binds these typed selectors to the same scope code that follows them
class MidplaneSourcePaths(NamedTuple):
    join_kind: str
    join_count: int
    owner_class: str
    profile_class: str
    end_field: str
    end_class: str
    end_mode_field: str
    end_mode: int
    depth_field: str
    depth_value_field: str


# the published scope and the generator use the same reviewed native path
KMidplaneSourcePaths = MidplaneSourcePaths(
    join_kind="join",
    join_count=1,
    owner_class="moExtrusion_c",
    profile_class="moProfileFeature_c",
    end_field="f818",
    end_class="moEndSpec_c",
    end_mode_field="f0c",
    end_mode=6,
    depth_field="f18",
    depth_value_field="f58",
)


# a midplane value is proven only for one join whose owner graph and end specification were read in full
def ReadMidplaneScope(
    Archive: SldprtArchive, Model: NativeModel, Operation: NativeOperation
) -> tuple[bool, bool]:
    Paths = KMidplaneSourcePaths
    if (
        Operation.kind != Paths.join_kind
        or Operation.termination_code != Paths.end_mode
        or sum(Value.kind == Paths.join_kind for Value in Model.operations)
        != Paths.join_count
    ):
        return False, False
    try:
        LinkValue = ReadNativeLink(
            Archive, Model.active_configuration_id, ReadSource=True
        )
        Feature, EndValue = ReadMidplaneOwner(Archive, Model, Operation, LinkValue)
    except (KeyError, TypeError, ValueError, IndexError, OverflowError, StructError):
        return False, False
    try:
        CheckMidplaneEnd(
            Archive.require(LinkValue.StreamName),
            Operation,
            Feature,
            EndValue,
            LinkValue,
        )
    except (KeyError, TypeError, ValueError, IndexError, OverflowError, StructError):
        return True, False
    return True, True


# the public operation must be the same record as the typed boss its profile and its datum
def ReadMidplaneOwner(
    Archive: SldprtArchive,
    Model: NativeModel,
    Operation: NativeOperation,
    LinkValue: NativeLink,
) -> tuple[NativeFeature, ArchiveNode]:
    Paths = KMidplaneSourcePaths
    if any(
        not Report.get("completed")
        or Report.get("missing_schemas")
        or Report.get("provisional_schemas")
        for Report in (
            LinkValue.ConfigValue.ReportValue,
            LinkValue.ResolvedValue.ReportValue,
        )
    ):
        raise ValueError("midplane scope requires a complete typed source graph")
    (Feature,) = (
        Value
        for Value in Model.features
        if Value.object_id == Operation.object_id
        and Value.class_name == Paths.owner_class
    )
    Nodes = IndexFeatures(LinkValue)
    Boss = RequireNative(Nodes[Operation.object_id], Paths.owner_class)
    BossStart, BossEnd = NodeSpan(Boss)
    (Parent,) = ReadParents(Boss)
    Profile = RequireNative(Parent, Paths.profile_class)
    ProfileId = NativeNodeId(Profile)
    EndValue = RequireNative(Boss.FieldsValue.get(Paths.end_field), Paths.end_class)
    EndStart, EndStop = NodeSpan(EndValue)
    DataValue = Archive.require(LinkValue.StreamName)
    if (
        Feature.native_offset is None
        or Feature.native_end is None
        or sum(Value.object_id == Operation.object_id for Value in Model.operations)
        != 1
        or not (
            Feature.native_stream == Operation.native_stream == LinkValue.StreamName
        )
        or not ReadNativeName(Boss) == Feature.name == Operation.name
        or BossStart + ReadTag(DataValue, BossStart).size != Feature.native_offset
        or BossEnd > Feature.native_end
        or ProfileId != Operation.profile_id
        or ProfileId not in Operation.dependencies
        or Profile is not Nodes[ProfileId]
        or not Feature.native_offset < EndStart < EndStop <= BossEnd
    ):
        raise ValueError("midplane operation differs from its typed owner")
    _ = ReadPrismFrame(Profile, LinkValue.ConfigValue.RootValue, Nodes, FrontOnly=False)
    return Feature, EndValue


# every optional end branch must be empty so the total depth is centered on the sketch plane
def CheckMidplaneEnd(
    DataValue: bytes,
    Operation: NativeOperation,
    Feature: NativeFeature,
    EndValue: ArchiveNode,
    LinkValue: NativeLink,
) -> None:
    Paths = KMidplaneSourcePaths
    EndStart, EndStop = NodeSpan(EndValue)
    Header = EndStart + ReadTag(DataValue, EndStart).size
    Words = KEndHead.unpack_from(DataValue, Header)
    Fields = EndValue.FieldsValue
    Reverse = Words[3]
    if (
        Header + KEndHead.size > EndStop
        or Reverse not in (0, 1)
        or Words != (0, 1, 0, Reverse, 0, Paths.end_mode, 0)
        or Operation.direction_code not in (None, Reverse)
        or tuple(
            Fields[Name] for Name in ("f08", "f88", "f8c", Paths.end_mode_field, "f10")
        )
        != (1, 0, Reverse, Paths.end_mode, 0)
        or any(
            Fields[Name] is not None for Name in ("f20", "f138", "f90", "fc8", "fd0")
        )
        or any(
            Fields[Name] != 0
            for Name in (
                "fa0",
                "fb8",
                "fbc",
                "fc0",
                "fc4",
                "fb0",
                "fb4",
                "f12c",
                "f130",
            )
        )
        or RequireNative(Fields["f140"], "moFromEndSpec_c").FieldsValue["t"] != 0
    ):
        raise ValueError("extrusion end is outside ordinary midplane semantics")
    for Name in ("f28", "f48", "fe0", "f100"):
        ListValue = NativeRecord(Fields[Name])
        if type(ListValue.get("n")) is not int or ListValue["n"] != 0:
            raise ValueError("midplane end owns an additional reference")
        if NativeRows(ListValue["items"]):
            raise ValueError("midplane end reference list is incomplete")
    Depth = ReadDepthOwner(LinkValue, RequireNative(Fields[Paths.depth_field]))
    Spans = tuple(
        NodeSpan(Value)
        for Value in (
            EndValue,
            Depth.DisplayValue,
            Depth.Dimension,
            Depth.Parameter,
        )
    )
    ParameterStart, ParameterEnd = Spans[-1]
    Value = RequireScalar(Depth.Parameter.FieldsValue[Paths.depth_value_field])
    if (
        any(
            not Outer[0] < Inner[0] < Inner[1] <= Outer[1]
            for Outer, Inner in zip(Spans, Spans[1:])
        )
        or Depth.Dimension.FieldsValue["f68"] != 0
        or ParameterEnd - 9 <= ParameterStart
        or DataValue[ParameterEnd - 1] != 0
        or Struct("<d").unpack_from(DataValue, ParameterEnd - 9)[0] != Value
        or Value / 2 <= 0
        or not IsFinite(Value * 1000)
    ):
        raise ValueError("midplane depth does not own its live local parameter")


# source comparisons need a finished byte span instead of a partially read node
def NodeSpan(NodeValue: ArchiveNode) -> tuple[int, int]:
    if NodeValue.StartOffset is None or NodeValue.EndOffset is None:
        raise ValueError("typed midplane node has no finished source span")
    return NodeValue.StartOffset, NodeValue.EndOffset
