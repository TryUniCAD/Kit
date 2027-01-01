from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import (
    ReadDatumFrame,
)
from convert.adapters.solidworks.Archive.Construction.System.SystemClasses import (
    KSystemFolders,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# an independent offset history must close over one fresh part without hidden producers or body maps
def ReadOffRoots(LinkValue: NativeLink) -> dict[int, ArchiveNode]:
    Config = LinkValue.ConfigValue
    Resolved = LinkValue.ResolvedValue
    RootValue = RequireNative(Config.RootValue, "moPart_c")
    if (
        LinkValue.SavedSource
        or Config.VersionValue != 19000
        or Resolved.VersionValue != Config.VersionValue
        or Resolved.MapBase != Config.MapValue.CounterValue
        or Resolved.ExtraFields is not None
        or any(
            Report.get("completed") is not True
            or Report.get("missing_schemas")
            or Report.get("provisional_schemas")
            for Report in (Config.ReportValue, Resolved.ReportValue)
        )
        or any(
            RootValue.FieldsValue[FieldName] is not None
            for FieldName in ("f9d8", "fa48", "fa50")
        )
    ):
        raise ValueError("offset history requires a complete generated part graph")
    Features = IndexFeatures(LinkValue)
    Roots = tuple(Features.values())
    Classes = tuple(NodeValue.ClassValue.NameValue for NodeValue in Roots)
    if (
        len(Roots) != len(KSystemFolders) + 8
        or frozenset(Classes[:-8]) != KSystemFolders
        or Classes[-8:]
        != (
            "moDetailCabinet_c",
            "moRefPlane_c",
            "moRefPlane_c",
            "moRefPlane_c",
            "moOriginProfileFeature_c",
            "moRefPlane_c",
            "moProfileFeature_c",
            "moExtrusion_c",
        )
        or tuple(ReadDatumFrame(Plane)[1] for Plane in Roots[-7:-4]) != (3, 2, 1)
    ):
        raise ValueError("offset history requires one supported plane profile and boss")
    return Features
