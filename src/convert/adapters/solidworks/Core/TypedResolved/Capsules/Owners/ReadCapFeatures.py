from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import (
    ReadDatumFrame,
)
from convert.adapters.solidworks.Archive.Construction.System.SystemClasses import (
    KSystemFolders,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# an independent capsule history needs a complete generated graph without prior solid owners or alternate feature branches
def ReadCapFeatures(Linked: NativeLink) -> dict[int, ArchiveNode]:
    Config = Linked.ConfigValue
    Resolved = Linked.ResolvedValue
    Owner = RequireNative(Config.RootValue, "moPart_c")
    Lists = tuple(
        RequireNative(Owner.FieldsValue.get(Field), "suObList")
        for Field in ("f9d8", "fa48", "fa50")
    )
    if (
        Linked.SavedSource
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
        or len(set(Lists)) != 3
        or any(
            Entry.FieldsValue.get("n") != 0
            or NativeRows(Entry.FieldsValue.get("items"))
            for Entry in Lists
        )
    ):
        raise ValueError("capsule requires a complete generated part graph")
    Features = IndexFeatures(Linked)
    Roots = tuple(Features.values())
    Classes = tuple(Feature.ClassValue.NameValue for Feature in Roots)
    if (
        len(Roots) != len(KSystemFolders) + 7
        or frozenset(Classes[:-7]) != KSystemFolders
        or Classes[-7:]
        != (
            "moDetailCabinet_c",
            "moRefPlane_c",
            "moRefPlane_c",
            "moRefPlane_c",
            "moOriginProfileFeature_c",
            "moProfileFeature_c",
            "moExtrusion_c",
        )
        or tuple(ReadDatumFrame(Plane)[1] for Plane in Roots[-6:-3]) != (3, 2, 1)
    ):
        raise ValueError(
            "capsule requires one profile and boss after the system features"
        )
    return Features
