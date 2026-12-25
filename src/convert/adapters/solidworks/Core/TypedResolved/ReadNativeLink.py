from collections.abc import Callable

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut import ReadResolvedMut
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KitResolvedStream
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink


# public semantic reads must enter through the same proven configuration and resolved alias chain
def ReadNativeLink(
    Archive: SldprtArchive,
    ConfigId: int | None,
    *,
    ReadSource: bool | None = False,
    ObserveBody: Callable[[GraphReader, ArchiveNode], None] | None = None,
) -> NativeLink:
    VersionValue = ContainerMo(Archive.streams)
    if (
        VersionValue != 19000
        or ConfigId != 0
        or Archive.format_version != 4
        or KitResolvedStream in Archive.streams
    ):
        raise BodyUnsupported(
            "typed model semantics require ordinary version 19000 Config-0"
        )
    ConfigName = "Contents/Config-0"
    StreamName = ConfigName + "-ResolvedFeatures"
    HeaderValue = ReadHeaderGraph(
        Archive.require(ConfigName + "-ModelHeader"), VersionValue
    )
    ManagerValue = ReadCmgrMut(Archive.require("Contents/CMgr"), VersionValue)
    SourceValue = (
        ManagerValue.RootValue.FieldsValue["f658"] == 1
        if ReadSource is None
        else ReadSource
    )
    ConfigValue = ReadConfigMut(
        Archive.require(ConfigName), VersionValue, HeaderValue, ReadSource=SourceValue
    )
    ContextValue = MakeLinkContext(ConfigValue, ManagerValue)
    ResolvedValue = ReadResolvedMut(
        Archive.require(StreamName),
        VersionValue,
        ConfigValue.MapValue,
        ContextValue,
        ReadSource=SourceValue,
        ObserveBody=ObserveBody,
    )
    return NativeLink(ConfigValue, ResolvedValue, ConfigName, StreamName, SourceValue)
