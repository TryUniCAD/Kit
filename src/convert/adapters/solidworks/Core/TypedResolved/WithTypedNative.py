from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartitionStream
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.BindExtrude import (
    BindDepth,
    BindExtrude,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import (
    CheckSavedPrism,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdPrism import ColdPrism
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.Lines.BindLineLoop import (
    BindLineLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadSavedBlindBody import (
    ReadSavedBlindBody,
)


# unsupported typed modes must stay explicit while established public readers retain their prior behavior
def WithTypedNative(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    if (
        ContainerMo(Archive.streams) != 19000
        or len(Model.sketches) != 1
        or len(Model.operations) != 1
    ):
        return Model
    SketchValue = Model.sketches[0]
    Operation = Model.operations[0]
    Saved = KPartitionStream in Archive.streams
    if Saved and (
        Operation.kind != "join"
        or len(Model.configurations) != 1
        or Operation.profile_id != SketchValue.object_id
    ):
        return Model
    try:
        LinkValue = ReadNativeLink(
            Archive, Model.active_configuration_id, ReadSource=Saved
        )
        NodesValue = IndexFeatures(LinkValue)
        Profile = RequireNative(NodesValue[SketchValue.object_id], "moProfileFeature_c")
        Owner = ReadExtrude(LinkValue, NodesValue[Operation.object_id], NodesValue)
        if Owner.ProfileValue is not Profile:
            return Model
        FrameValue = ReadPrismFrame(
            Profile, LinkValue.ConfigValue.RootValue, NodesValue
        )
        Reference = RequireNative(Profile.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
        PlaneId = NativeRecord(Reference.FieldsValue.get("ff0")).get("f00")
        if type(PlaneId) is not int or not any(
            Plane.object_id == PlaneId for Plane in Model.planes
        ):
            return Model
        Bound = BindLineLoop(
            ReplaceValue(SketchValue, support_plane_id=PlaneId), Profile, LinkValue
        )
        if Bound is None:
            return Model
    except (KeyError, TypeError, ValueError):
        return Model
    Typed = ReplaceValue(
        Model,
        sketches=(ReplaceValue(Bound, TypedFrame=FrameValue),),
        features=tuple(
            (
                BindDepth(Feature, Owner)
                if Feature.object_id == Operation.object_id
                else Feature
            )
            for Feature in Model.features
        ),
        operations=(BindExtrude(Operation, Owner),),
    )
    if not Saved:
        return Typed
    try:
        if Bound.TypedLines is None:
            return Model
        Record, Geometry = ReadSavedBlindBody(
            Archive, LinkValue, Owner.NodeValue, len(Bound.TypedLines.OrderValue)
        )
        if not Geometry.bodies:
            return Model
        Expected = ColdPrism(Typed, Geometry.bodies[0].id)
        if Expected is None:
            return Model
        CheckSavedPrism(Geometry, Expected)
    except (KeyError, TypeError, ValueError, OverflowError):
        return Model
    return ReplaceValue(Typed, saved_blind_body=Record)
