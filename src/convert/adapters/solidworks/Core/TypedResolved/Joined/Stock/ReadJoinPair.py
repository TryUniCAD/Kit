from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.CheckJoinAtoms import (
    CheckJoinAtoms,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.CheckJoinHeader import (
    CheckJoinHeader,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinBox import (
    ReadJoinBox,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinDepth import (
    ReadJoinDepth,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinPlane import (
    ReadJoinPlane,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# only a fresh joined history with two independent drivers can recover a single raised stock
def ReadJoinPair(
    Linked: NativeLink, Filename: str
) -> tuple[ThroughStock, ThroughStock]:
    if (
        Linked.SavedSource
        or Linked.ConfigName != "Contents/Config-0"
        or Linked.ConfigValue.VersionValue != 19000
        or Linked.ResolvedValue.VersionValue != 19000
        or Linked.ConfigValue.ReportValue.get("completed") is not True
        or Linked.ResolvedValue.ReportValue.get("completed") is not True
        or len(Linked.ResolvedValue.RootsValue) not in (21, 22)
    ):
        raise ValueError("joined read requires a complete fresh part graph")
    Features = IndexFeatures(Linked)
    Outline, First, Profile, Second, *Following = tuple(Features.values())[17:]
    if Following:
        _ = RequireNative(Following[0], "moRefAxis_c")
    _ = RequireNative(Outline, "moProfileFeature_c")
    _ = RequireNative(Profile, "moProfileFeature_c")
    _ = RequireNative(First, "moExtrusion_c")
    _ = RequireNative(Second, "moICE_c")
    if (
        FieldInt(First.FieldsValue, "f810") != -1
        or FieldInt(Second.FieldsValue, "f810") != 0
    ):
        raise ValueError("joined history requires the plate before its raised boss")
    NameValue = CheckJoinHeader(Linked, Filename, First, Second, *Following)
    PartValue = Linked.ConfigValue.RootValue
    CheckJoinAtoms(PartValue, First, Second)
    Plane = ReadJoinPlane(PartValue, Features, Outline)
    if ReadJoinPlane(PartValue, Features, Profile) is not Plane:
        raise ValueError("joined profiles must share one front plane")
    BaseDrive = ReadJoinDepth(Linked, Outline, First)
    JoinDrive = ReadJoinDepth(Linked, Profile, Second)
    if (
        BaseDrive.DisplayValue is JoinDrive.DisplayValue
        or BaseDrive.HandleValue is JoinDrive.HandleValue
        or BaseDrive.Parameter is JoinDrive.Parameter
        or BaseDrive.Dimension.FieldsValue["f50"]
        == JoinDrive.Dimension.FieldsValue["f50"]
    ):
        raise ValueError("joined bosses require independent blind depth owners")
    Plate = ReadJoinBox(
        Linked, NameValue, Plane, Outline, First, BaseDrive, IsPlate=True
    )
    Raised = ReadJoinBox(
        Linked, NameValue, Plane, Profile, Second, JoinDrive, IsPlate=False
    )
    if not Plate.DepthValue < Raised.DepthValue or not all(
        Plate.VerticesValue[0][Index]
        < Raised.VerticesValue[0][Index]
        < Raised.VerticesValue[2][Index]
        < Plate.VerticesValue[2][Index]
        for Index in (0, 1)
    ):
        raise ValueError("joined boss must rise strictly inside the plate")
    return Plate, Raised
