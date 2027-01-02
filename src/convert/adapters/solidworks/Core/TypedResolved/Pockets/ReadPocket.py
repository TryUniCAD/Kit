from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Blind.BlindEndInput import (
    BlindEndInput,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.ReadCapPlane import (
    ReadCapPlane,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffBoss import (
    CheckOffBoss,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffDrivers import (
    CheckOffDrive,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.Circle.ReadToolCircle import (
    ReadToolCircle,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketOwner import (
    PocketOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.ReadPocketBase import (
    ReadPocketBase,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.ReadPocketCut import (
    ReadPocketCut,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# both profiles must address the same stock datum and the two depth handles must identify separate features
def ReadPocket(
    Model: NativeModel, Archive: SldprtArchive
) -> tuple[NativeModel, PocketOwner]:
    Locator, Epoch = BossIdentity(Archive)
    Linked = ReadNativeLink(Archive, 0)
    Features = IndexFeatures(Linked)
    Origin, Outline, Stock, Profile, Cutter = tuple(Features.values())[-5:]
    RootValue = Linked.ConfigValue.RootValue
    Plane, Frame, AxisValue = ReadCapPlane(
        RootValue, Features, RequireNative(Origin, "moOriginProfileFeature_c"), Outline
    )
    BossValue = ReadExtrude(Linked, Stock, Features)
    CheckOffBoss(BossValue, Outline)
    CheckOffDrive(BossValue.DepthValue, NativeNodeId(Stock) + 1)
    CutValue = ReadPocketCut(Linked, Profile, Cutter)
    if (
        AxisValue != "z"
        or ReadPrismFrame(Profile, RootValue, Features) != Frame
        or BossValue.DepthValue.Parameter is CutValue.DepthValue.Parameter
        or Outline.FieldsValue.get("pd_f80") is Profile.FieldsValue.get("pd_f80")
    ):
        raise ValueError(
            "pocket features require a common front datum and separate editable owners"
        )
    for Drawing, Operation, Extrusion in zip(
        Model.sketches, Model.operations, (BossValue, CutValue), strict=True
    ):
        if (
            Drawing.object_id != NativeNodeId(Extrusion.ProfileValue)
            or Drawing.name != ReadNativeName(Extrusion.ProfileValue)
            or Drawing.support_plane_id != NativeNodeId(Plane)
            or Operation.object_id != NativeNodeId(Extrusion.NodeValue)
            or Operation.name != ReadNativeName(Extrusion.NodeValue)
            or Operation.profile_id != Drawing.object_id
        ):
            raise ValueError(
                "pocket sketch identities disagree with the generated timeline"
            )
    Circle, RadialMode, Radial, Shape = ReadToolCircle(Profile, Linked)
    BaseValue = ReadPocketBase(Linked, Model, BossValue, PureWindowsPath(Locator).stem)
    Depth = RequireScalar(CutValue.DepthValue.DepthValue.native_value)
    PlanValue = PocketPlan(
        BaseValue,
        ReadNativeName(Profile),
        ReadNativeName(Cutter),
        Circle,
        BlindEndInput(Depth, True, 19000),
        RadialMode,
    )
    Rectangle, ToolValue = Model.sketches
    if Rectangle.TypedLines is None:
        raise ValueError("pocket stock has no resolved sketch edges")
    Updated = ReplaceValue(
        ToolValue, TypedCurve=Shape, dimensions=() if Radial is None else (Radial,)
    )
    Owner = PocketOwner(PlanValue, Frame, BossValue, CutValue, Radial, Locator, Epoch)
    return ReplaceValue(Model, sketches=(Rectangle, Updated)), Owner
