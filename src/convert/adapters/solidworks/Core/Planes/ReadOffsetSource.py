from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Planes.OffsetPlaneSource import OffsetSource
from convert.adapters.solidworks.Core.Planes.OffsetSourceError import OffsetRefusal
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Planes.ReadOffsetControl import ReadOffsetParam
from convert.adapters.solidworks.Core.Planes.ReadOffsetFrame import ReadOffsetFrame
from convert.adapters.solidworks.Core.Planes.ReadOffsetOwner import ReadOffsetOwner
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# only complete actual source roots can establish selected construction and control ownership
def ReadOffsetGraph(
    Archive: SldprtArchive, ConfigId: int | None
) -> tuple[OffsetSource, ...]:
    LinkValue = ReadNativeLink(Archive, ConfigId, ReadSource=True)
    if any(
        Report.get("completed") is not True
        or Report.get("missing_schemas")
        or Report.get("provisional_schemas")
        for Report in (
            LinkValue.ConfigValue.ReportValue,
            LinkValue.ResolvedValue.ReportValue,
        )
    ):
        raise ValueError("offset planes require complete source graph closure")
    Nodes = IndexFeatures(LinkValue)
    Features = tuple(
        (Feature, Geometry)
        for Feature in Nodes.values()
        if Feature.ClassValue.NameValue == "moRefPlane_c"
        and isinstance((Geometry := Feature.FieldsValue.get("f6f8")), ArchiveNode)
        and Geometry.ClassValue.NameValue == "moFaceRefPlnData_c"
    )
    try:
        Result: list[OffsetSource] = []
        for Feature, Geometry in Features:
            Geometry = RequireNative(Geometry, "moFaceRefPlnData_c")
            Parents = NativeRecord(Feature.FieldsValue.get("f60"))
            ParentList = NativeRecord(Parents.get("list"))
            if (
                ParentList.get("n") != 0
                or ParentList.get("items") != ()
                and ParentList.get("items") != []
                or Parents.get("tail") != 0
            ):
                raise ValueError("offset source has an alternate parent concept list")
            Parent = ReadOffsetOwner(Geometry, LinkValue.ConfigValue.RootValue, Nodes)
            Dimension, Parameter, Display = ReadOffsetParam(Geometry)
            if any(
                Value.ParameterValue is Parameter or Value.DimensionValue is Dimension
                for Value in Result
            ):
                raise ValueError("offset planes alias another construction control")
            Result.append(
                OffsetSource(
                    LinkValue,
                    Feature,
                    Geometry,
                    Parent,
                    Dimension,
                    Parameter,
                    Display,
                    ReadOffsetFrame(Geometry, Parent, Parameter),
                )
            )
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as ErrorInfo:
        raise OffsetRefusal(
            tuple(NativeNodeId(Feature) for Feature, _ in Features), str(ErrorInfo)
        ) from ErrorInfo
    return tuple(Result)
