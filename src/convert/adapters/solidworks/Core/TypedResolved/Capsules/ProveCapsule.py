from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Capsules.MakeCapPart import (
    MakeCapPart,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CapsulePlan import (
    CapsulePlan,
)
from convert.adapters.solidworks.Archive.Construction.Units.UnitInput import UnitInput
from convert.adapters.solidworks.Archive.Construction.Units.UnitVocabulary import (
    KLengthCodes,
    KUnitClasses,
)
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CapsuleOwner import (
    CapsuleOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.ReadCapOwners import (
    ReadCapOwners,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# document units own keyword display while the analysis table uses metres for both authoring modes
def CapLengthUnit(Linked: NativeLink) -> str:
    RootValue = Linked.ConfigValue.RootValue
    Table = RequireNative(RootValue.FieldsValue.get("f9b8"), "moUnitsTable_c")
    RowsValue = NativeRows(Table.FieldsValue.get("items"))
    Length = RequireNative(RowsValue[0].get("o"), KUnitClasses["length"])
    LengthCode = FieldInt(Length.FieldsValue, "fb0")
    if LengthCode == KLengthCodes["m"]:
        return "m"
    if LengthCode != KLengthCodes["mm"]:
        raise ValueError("unrecognized capsule document units")
    return "mm"


# reconstruction must use the same length code while preserving the original angular convention
def CapUnits(Linked: NativeLink, Default: UnitInput) -> UnitInput:
    if CapLengthUnit(Linked) == "m":
        return UnitInput("m", Default.AngleUnit, "mks", Default.DecimalPlaces)
    return Default


# typed graph owners must identify the same configuration sketch and blind boss as the public feature index
def ReadCapPlan(Model: NativeModel, Owner: CapsuleOwner, NameValue: str) -> CapsulePlan:
    (Config,) = Model.configurations
    (Sketch,) = Model.sketches
    (Operation,) = Model.operations
    BossValue = Owner.BossValue
    ProfileId = NativeNodeId(BossValue.ProfileValue)
    Depth = BossValue.DepthValue.DepthValue.native_value
    if (
        Config.configuration_id != 0
        or Operation.object_id != NativeNodeId(BossValue.NodeValue)
        or Operation.name != ReadNativeName(BossValue.NodeValue)
        or Operation.profile_id != ProfileId
        or Sketch.object_id != ProfileId
        or Sketch.name != ReadNativeName(BossValue.ProfileValue)
        or Sketch.support_plane_id != NativeNodeId(Owner.PlaneValue)
        or Depth is None
        or Depth < 1e-14
    ):
        raise ValueError("inconsistent capsule feature identities")
    return CapsulePlan(
        NameValue,
        Config.name,
        ReadNativeName(Owner.PlaneValue),
        Sketch.name,
        Operation.name,
        Depth,
        Owner.PointValues,
        Owner.AxisValue,
    )


# every stream including support presentation and history must be recreated from the same semantic inputs
def ProveCapsule(Model: NativeModel, Archive: SldprtArchive) -> CapsuleOwner:
    Locator, Epoch = BossIdentity(Archive)
    Output = RequirePartPath(Locator, Epoch)
    Linked = ReadNativeLink(Archive, 0)
    Owner = ReadCapOwners(Linked)
    PlanValue = ReadCapPlan(Model, Owner, PureWindowsPath(Locator).stem)
    Recipe = MakePartRecipe(PlanValue, Epoch)
    Settings = ReplaceValue(
        Recipe,
        DocumentUnits=CapUnits(Linked, Recipe.DocumentUnits),
        OutputValue=Output,
        SystemValue=ReplaceValue(Recipe.SystemValue, OriginAxis=Owner.AxisValue),
    )
    Prepared = MakeCapPart(PlanValue, Settings)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError("generated capsule disagrees with its complete design")
    return Owner
