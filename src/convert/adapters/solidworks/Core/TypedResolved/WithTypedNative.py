from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartitionStream
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.BindEmptyMaster import (
    BindEmptyMaster,
)
from convert.adapters.solidworks.Core.TypedResolved.BindExtrude import (
    BindDepth,
    BindExtrude,
)
from convert.adapters.solidworks.Core.TypedResolved.Equations.TryWidthDepth import (
    TryWidthDepth,
)
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import (
    CheckSavedPrism,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdPrism import ColdPrism
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.Lines.BindLineLoop import (
    BindLineLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ProjectTyped import ProjectTyped
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadSavedBlindBody import (
    ReadSavedAtom,
    ReadSavedBody,
)


# unsupported typed modes must stay explicit while established public readers retain their prior behavior
def WithTypedNative(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    SingleBoss = (
        ContainerMo(Archive.streams) == 19000
        and len(Model.sketches) == 1
        and len(Model.operations) == 1
    )
    try:
        LinkValue = ReadNativeLink(Archive, Model.active_configuration_id)
        Projected = WithPrismFrame(ProjectTyped(Model, LinkValue), LinkValue, Archive)
    except (ValueError, TypeError, KeyError) as ErrorInfo:
        SavedValue = TrySavedNative(Model, Archive) if SingleBoss else None
        if SavedValue is not None:
            return SavedValue
        Related = TryWidthDepth(Model, Archive)
        if Related is not None:
            return Related
        return ReplaceValue(
            Model,
            diagnostics=(
                *Model.diagnostics,
                f"typed resolved semantics unavailable: {ErrorInfo}",
            ),
            TypedGraph={
                "status": "unsupported",
                "archive_version": ContainerMo(Archive.streams),
                "configuration_id": Model.active_configuration_id,
                "diagnostic": str(ErrorInfo),
                "full_linked_graph": False,
                "typed_geometry_projection": False,
                "typed_assembly_mates": False,
                "public_writer_qualified": False,
            },
        )
    SavedValue = TrySavedNative(Projected, Archive) if SingleBoss else None
    return Projected if SavedValue is None else SavedValue


# a cold single boss also keeps the typed loop frame so its analytic prism can be derived
def WithPrismFrame(
    Model: NativeModel, LinkValue: NativeLink, Archive: SldprtArchive
) -> NativeModel:
    if (
        len(Model.sketches) != 1
        or len(Model.operations) != 1
        or Model.sketches[0].TypedFrame is not None
        or any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
    ):
        return Model
    try:
        Typed, _ = BindPrismIntent(Model, LinkValue)
    except (KeyError, TypeError, ValueError):
        return Model
    (SketchValue,), (Bound,) = Model.sketches, Typed.sketches
    return ReplaceValue(
        Model,
        sketches=(
            ReplaceValue(
                SketchValue,
                TypedLines=SketchValue.TypedLines or Bound.TypedLines,
                TypedFrame=Bound.TypedFrame,
            ),
        ),
    )


# saved source parts keep the strict single blind boss lane only for dimension free loops while every other archive uses the general projection
def TrySavedNative(Model: NativeModel, Archive: SldprtArchive) -> NativeModel | None:
    HasActive = KPartitionStream in Archive.streams
    try:
        LinkValue = ReadNativeLink(
            Archive,
            Model.active_configuration_id,
            ReadSource=True if HasActive else None,
        )
    except (KeyError, TypeError, ValueError):
        return None
    if not LinkValue.SavedSource:
        return None
    if not HasActive and any(
        KCacheStation.fullmatch(Record.name) for Record in Archive.records
    ):
        return None
    try:
        Typed, Owner = BindPrismIntent(Model, LinkValue)
        if any(Sketch.dimensions for Sketch in Typed.sketches):
            return None
        return BindSavedPrism(Typed, Owner, LinkValue, Archive, HasActive=HasActive)
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


# source geometry requires agreement between the typed sketch and the existing public owners
def BindPrismIntent(
    Model: NativeModel, LinkValue: NativeLink
) -> tuple[NativeModel, ExtrudeOwner]:
    (SketchValue,), (Operation,) = Model.sketches, Model.operations
    if (
        Operation.kind != "join"
        or len(Model.configurations) != 1
        or Operation.profile_id != SketchValue.object_id
    ):
        raise ValueError("saved source requires one configured terminal blind boss")
    NodesValue = IndexFeatures(LinkValue)
    Profile = RequireNative(NodesValue[SketchValue.object_id], "moProfileFeature_c")
    Owner = ReadExtrude(LinkValue, NodesValue[Operation.object_id], NodesValue)
    if Owner.ProfileValue is not Profile:
        raise ValueError("the typed draft does not reach the selected profile")
    FrameValue = ReadPrismFrame(Profile, LinkValue.ConfigValue.RootValue, NodesValue)
    Reference = RequireNative(Profile.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
    PlaneId = NativeRecord(Reference.FieldsValue.get("ff0")).get("f00")
    if type(PlaneId) is not int or not any(
        Plane.object_id == PlaneId for Plane in Model.planes
    ):
        raise ValueError("the typed profile has no matching public support plane")
    Bound = BindLineLoop(
        ReplaceValue(SketchValue, support_plane_id=PlaneId), Profile, LinkValue
    )
    if Bound is None:
        raise ValueError("the typed profile has no ordinary closed line loop")
    return (
        ReplaceValue(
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
        ),
        Owner,
    )


# saved analytic and cached solids must both identify the actual configured output before publication
def BindSavedPrism(
    Typed: NativeModel,
    Owner: ExtrudeOwner,
    LinkValue: NativeLink,
    Archive: SldprtArchive,
    *,
    HasActive: bool,
) -> NativeModel:
    if not HasActive:
        _ = ReadSavedAtom(LinkValue, Owner.NodeValue)
        return Typed
    LineLoop = Typed.sketches[0].TypedLines
    if LineLoop is None:
        raise ValueError("the saved prism owns no closed line loop")
    Record, Geometry = ReadSavedBody(
        Archive, LinkValue, Owner.NodeValue, len(LineLoop.OrderValue)
    )
    if not Geometry.bodies:
        raise ValueError("the selected partition owns no analytical body")
    Expected = ColdPrism(Typed, Geometry.bodies[0].id)
    if Expected is None:
        raise ValueError("the typed profile cannot reconstruct its expected prism")
    CheckSavedPrism(Geometry, Expected)
    return ReplaceValue(
        Typed,
        features=BindEmptyMaster(Typed.features, LinkValue),
        saved_blind_body=Record,
    )
