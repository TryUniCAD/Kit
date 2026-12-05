from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor


# the empty draft and surface fields lead to a typed start record
def ReadStartHead(
    Cursor: ArchiveCursor, KindValue: str, State: int, SecondRead: bool = False
) -> int:
    if not SecondRead:
        Cursor.ReadNull()
    RequireArch(
        Cursor.ReadValue("<BHBHd6i"),
        (1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0),
        "guarded empty end surface and draft fields",
    )
    Cursor.ReadNull()
    Cursor.ReadNull()
    RequireArch(
        Cursor.ReadInts("<4i2H3i"),
        (0,) * 6 + (State, 0, 0),
        "guarded end feature fields",
    )
    _, _, Origin = Cursor.TakePointer(("moFromEndSpec_c",), KindValue, CompactOnly=True)
    return Origin
