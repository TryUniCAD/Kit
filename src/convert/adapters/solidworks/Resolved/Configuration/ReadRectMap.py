from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Config.OrdinaryMap import ReadOrdinaryMap
from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Resolved.Configuration.ConfigMapCursor import (
    ConfigMapCursor,
)


# saved configuration variants must retain complete grammar validation before their map seeds profile reading
def ReadRectMap(
    ConfigData: bytes, Generation: int, HeaderData: bytes | None
) -> tuple[ArchiveCursor, bool, bool]:
    try:
        ConfigMap, MapWalk = ReadOrdinaryMap(ConfigData, Generation)
        return ConfigMap, MapWalk["atom_count"] == 1, not MapWalk["regions"]
    except ArchiveError:
        if HeaderData is None:
            raise
    try:
        HeaderValue = ReadHeaderGraph(HeaderData, Generation)
        GraphValue = ReadConfigMut(ConfigData, Generation, HeaderValue)
    except (KeyError, TypeError, ValueError) as Error:
        raise ArchiveError("saved rectangle configuration is unsupported") from Error
    ReportValue = GraphValue.ReportValue
    if (
        not ReportValue.get("completed")
        or ReportValue.get("missing_schemas")
        or ReportValue.get("provisional_schemas")
    ):
        raise ArchiveError("saved rectangle requires a complete configuration graph")
    return ConfigMapCursor(ConfigData, GraphValue), True, False
