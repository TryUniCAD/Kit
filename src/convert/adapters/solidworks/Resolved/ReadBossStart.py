from convert.adapters.solidworks.Container.Archive import KClassRefKind, KDefinitionKind
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Resolved.BossDepth import DepthDisplay, ReadBossDepth
from convert.adapters.solidworks.Resolved.Start.ReadStartHead import ReadStartHead


# offset starts need their own live display owner before the enclosing extrusion can close
def ReadBossStart(
    Cursor: ArchiveCursor, SecondRead: bool = False
) -> tuple[int, DepthDisplay | None, bool, int]:
    Origin = ReadStartHead(Cursor, KDefinitionKind, 0, SecondRead)
    (ModeValue,) = Cursor.ReadInts("<i")
    RequireArch(ModeValue in (0, 5), True, "witnessed sketch plane or offset start")
    if ModeValue == 0:
        _ = Cursor.ReadInts("<5i")
        return Origin, None, False, ModeValue
    Display = ReadBossDepth(Cursor, KClassRefKind, AllowCacheRoundoff=True)
    (ReverseValue,) = Cursor.ReadInts("<i")
    RequireArch(ReverseValue in (0, 1), True, "witnessed offset direction flag")
    _ = Cursor.ReadInts("<5i")
    return Origin, Display, bool(ReverseValue), ModeValue
