from typing import TypedDict

from convert.adapters.solidworks.Container.Archive import (
    KClassRefKind,
    KDefinitionKind,
    ReadTag,
)
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Resolved.BossDepth import DepthDisplay, ReadBossDepth


# the saved end specification determines one signed direction and its termination
class EndSpec(TypedDict):
    offset: int
    object_index: int
    single_end: int
    flip: int
    direction: int
    conditions: tuple[int, int]


# the blind end points to its depth display before the end record continues
class BlindEnd(EndSpec):
    depth_dimension_offset: int
    depth_dimension_class: int


# successful closure retains the complete display and exact feature boundary
class BossClose(TypedDict):
    depth_display: DepthDisplay
    second_depth_display: DepthDisplay | None
    from_end_object: int
    start_display: DepthDisplay | None
    start_reversed: bool
    start_mode: int
    end: int


# supported operations may expose only the single end route with no direction reference
def ReadEndHead(
    Cursor: ArchiveCursor,
    KindValue: str,
    Directions: tuple[int, ...] = (0,),
    SingleEnds: tuple[int, ...] = (1,),
) -> EndSpec:
    Offset = Cursor.Offset
    _, _, SpecValue = Cursor.TakePointer(("moEndSpec_c",), KindValue, CompactOnly=True)
    Cursor.ReadNull()
    Single, FlipValue, Direction = Cursor.ReadInts("<3i")
    RequireArch(
        Single in SingleEnds and FlipValue == 0, True, "witnessed extrusion end mode"
    )
    RequireArch(Direction in Directions, True, "witnessed extrusion direction")
    Cursor.ReadNull()
    First, Second = Cursor.ReadInts("<2i")
    return {
        "offset": Offset,
        "object_index": SpecValue,
        "single_end": Single,
        "flip": FlipValue,
        "direction": Direction,
        "conditions": (First, Second),
    }


# both termination slots must agree with the blind layout before reading the display
def ReadBlindEnd(
    Cursor: ArchiveCursor,
    Directions: tuple[int, ...],
    Terminations: tuple[int, ...] = (0,),
    SingleEnds: tuple[int, ...] = (1,),
) -> BlindEnd:
    SpecValue = ReadEndHead(Cursor, KDefinitionKind, Directions, SingleEnds)
    RequireArch(
        SpecValue["conditions"][0] in Terminations
        and SpecValue["conditions"][1] == 0
        and (SpecValue["single_end"] == 1 or SpecValue["conditions"] == (0, 0)),
        True,
        "witnessed boss end conditions",
    )
    TagValue = ReadTag(Cursor.BlobValue, Cursor.Offset)
    RequireArch(
        (TagValue.kind, Cursor.Classes.get(TagValue.index)),
        (KClassRefKind, "moDisplayDistanceDim_c"),
        "typed depth display boundary",
    )
    return {
        **SpecValue,
        "depth_dimension_offset": Cursor.Offset,
        "depth_dimension_class": TagValue.index,
    }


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


# the ordinary blind boss starts from its sketch plane
def ReadEndTail(Cursor: ArchiveCursor, KindValue: str, State: int) -> int:
    Origin = ReadStartHead(Cursor, KindValue, State)
    RequireArch(Cursor.ReadInts("<i"), (0,), "extrusion starts from its sketch plane")
    _ = Cursor.ReadInts("<5i")
    return Origin


# the modeled depth and the starting plane record must both finish before the feature returns
def ReadBossClose(
    Cursor: ArchiveCursor, AllowOffset: bool = False, SecondDepth: bool = False
) -> BossClose:
    from convert.adapters.solidworks.Resolved.ReadBossStart import ReadBossStart

    Depth = ReadBossDepth(Cursor, AllowCacheRoundoff=AllowOffset)
    Other = (
        ReadBossDepth(Cursor, KClassRefKind, AllowCacheRoundoff=True)
        if SecondDepth
        else None
    )
    RequireArch(
        Other is None
        or (
            Other["dimension"]["metres"] > 0
            and Other["dimension"]["native_dimension_id"]
            != Depth["dimension"]["native_dimension_id"]
            and Other["dimension"]["parameter_object"]
            != Depth["dimension"]["parameter_object"]
        ),
        True,
        "independent positive secondary depth owner",
    )
    if AllowOffset:
        Origin, Start, IsReversed, StartMode = ReadBossStart(Cursor, SecondDepth)
    else:
        Origin = ReadEndTail(Cursor, KDefinitionKind, 0)
        Start, IsReversed, StartMode = None, False, 0
    RequireArch(Cursor.ReadValue("<di"), (0, -1), "guarded extrusion return state")
    return {
        "depth_display": Depth,
        "second_depth_display": Other,
        "from_end_object": Origin,
        "start_display": Start,
        "start_reversed": IsReversed,
        "start_mode": StartMode,
        "end": Cursor.Offset,
    }
