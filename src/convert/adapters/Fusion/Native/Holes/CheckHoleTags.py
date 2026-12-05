from typing import cast as CastValue

from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleState import ReadHoleState
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ConeNode import ConeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags


# geometric source signatures compare selected carrier identities without depending on journal slot allocation
def HolePlaneKey(Table: LiveTable, FaceRef: int) -> tuple[object, ...]:
    FaceValue = RequireLive(Table, FaceRef, FaceNode)
    Plane = RequireLive(Table, FaceValue.Surface, PlaneNode)
    return (
        Plane.OriginCm,
        Plane.Normal,
        Plane.ReferenceAxis,
        Plane.ReversedV,
        Plane.ULower,
        Plane.UUpper,
        Plane.VLower,
        Plane.VUpper,
    )


# current face names must derive from the actual source stock or selected hole tool rather than fixed observed labels
def CheckHoleTags(
    Graph: NativeGraph, Proof: HoleGraphProof, State: HoleBodyState, Cache: LiveTable
) -> None:
    Source = Proof.Source
    Original = ReadHoleState(Source.Table, Source.BodySlot)
    OriginalTags = {
        HolePlaneKey(Source.Table, FaceRef): HoleOwnerTags(Source.Table, FaceRef)
        for FaceRef in Original.FaceRefs
    }
    ToolState = ReadHoleState(Cache, 1)
    ToolTags = {
        (
            HolePlaneKey(Cache, FaceRef)
            if isinstance(
                Cache.Entities[RequireLive(Cache, FaceRef, FaceNode).Surface], PlaneNode
            )
            else ("cylinder",)
        ): HoleOwnerTags(Cache, FaceRef)
        for FaceRef in ToolState.FaceRefs
    }
    Manager = ResolveField(
        Graph, Source.Context.Fragment, "rFeatureIdManager", "DcFeatureIdManager"
    )
    Operations = tuple(
        IntegerValue(Value.First)
        for Value in MappingItems(Manager.Fields["featureIdMap"])
        if IntegerValue(Value.Second) == Source.Feature.ObjectId
    )
    if len(Operations) != 1 or len(OriginalTags) != 6 or len(ToolTags) != 3:
        raise ValueError("Hole names have an ambiguous source feature allocation")
    for Label in ToolTags.values():
        if (
            Label.OperationIds != Operations
            or Label.SecondaryId != 0
            or Label.ApproachId != 0
        ):
            raise ValueError("Hole tool name belongs to another operation")
    Expected = {
        **OriginalTags,
        **{
            NameKey: Value
            for NameKey, Value in ToolTags.items()
            if NameKey == ("cylinder",)
            or CastValue(tuple[float, float, float], NameKey[0])[2] * 10
            == Proof.Shape.Position.z - Proof.Shape.HoleDepth
        },
    }
    Actual: dict[tuple[object, ...], FeatureTag] = {}
    for FaceRef in State.FaceRefs:
        Surface = RequireLive(State.Table, FaceRef, FaceNode).Surface
        NameKey = (
            ("cylinder",)
            if isinstance(
                State.Table.Entities[StableRef(State.Table, Surface)], ConeNode
            )
            else HolePlaneKey(State.Table, FaceRef)
        )
        Actual[NameKey] = HoleOwnerTags(State.Table, FaceRef)
    if Actual != Expected or HoleOwnerTags(State.Table, State.BodyRef) != HoleOwnerTags(
        Source.Table, Source.BodySlot
    ):
        raise ValueError(
            "Hole final names do not preserve exact stock and tool ownership"
        )
    Stock = ReadHoleState(Cache, 4)
    if {
        HolePlaneKey(Cache, FaceRef): HoleOwnerTags(Cache, FaceRef)
        for FaceRef in Stock.FaceRefs
    } != OriginalTags:
        raise ValueError("Hole cached stock names differ from the selected predecessor")
    SupportTag = next(
        Value
        for NameKey, Value in OriginalTags.items()
        if CastValue(tuple[float, float, float], NameKey[0])[2] * 10
        == Proof.Shape.Position.z
        and NameKey[1] == (0.0, 0.0, 1.0)
    )
    if HoleOwnerTags(Cache, 2) != SupportTag or HoleOwnerTags(Cache, 3) != SupportTag:
        raise ValueError(
            "Hole cached support faces do not own the selected predecessor name"
        )
