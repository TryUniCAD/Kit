from convert.Formats.Fusion.BrepCodec.Journal.Reading.ReadModelHead import ReadModelHead
from convert.Formats.Fusion.BrepCodec.Journal.Reading.ReadStateNode import ReadStateNode
from convert.Formats.Fusion.BrepCodec.Journal.Reading.ReadStreamNode import (
    ReadStreamNode,
)
from convert.Formats.Fusion.BrepCodec.Journal.States.DeltaState import DeltaState
from convert.Formats.Fusion.MetaCursor import MetaCursor
from convert.Formats.Fusion.Moves.MoveAsmNames import ReadMoveNames
from convert.Formats.Fusion.Topology.AsmEdge.AsmFields import ReadAsmInt
from convert.Formats.Fusion.Topology.AsmEdge.AsmPrism import ReadAsmBody, ReadAsmPrism
from convert.Formats.Fusion.Topology.AsmEdge.AsmRevisions import (
    ReadAsmRevision,
    RemapAsmRefs,
)
from convert.Formats.Fusion.Topology.AsmEdge.PrismCache import ReadPrismCache
from interchange.brep.Topology.BrepModel import BrepModel
from convert.Formats.Fusion.Topology.AsmEdge.AsmHistory import AsmHistory
from convert.Formats.Fusion.Topology.AsmEdge.AsmLocation import AsmLocation
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import (
    KAsmToken,
    AsmRecord,
    AsmTable,
    ReadAsmName,
    ReadAsmRecord,
)
from convert.Formats.Fusion.Topology.AsmEdge.ReadSlotChanges import ReadSlotChanges


# width four sections preserve exact record offsets and require their declared boundary sentinel
def ReadMoveSection(
    Cursor: MetaCursor,
    Sentinel: str,
) -> tuple[tuple[AsmRecord, ...], tuple[AsmLocation, ...]]:
    Records: list[AsmRecord] = []
    Locations: list[AsmLocation] = []
    for _ in range(8192):
        StartOffset = Cursor.Offset
        NameValue = ReadAsmName(Cursor)
        if NameValue == Sentinel:
            return tuple(Records), tuple(Locations)
        if NameValue.startswith(("Begin-", "End-")) or NameValue in (
            "history_stream",
            "delta_state",
        ):
            raise ValueError("Unexpected Fusion Move ASM section boundary")
        Records.append(ReadAsmRecord(Cursor, NameValue, 4))
        Locations.append(AsmLocation(StartOffset, Cursor.Offset))
    raise ValueError("Oversized Fusion Move ASM history section")


# the measured move history has exactly three closed slots bound to its native start and end states
def ReadMoveHist(BlobData: bytes, StartState: int, EndState: int) -> AsmHistory:
    if len(BlobData) > 2 * 1024 * 1024:
        raise ValueError("Oversized Fusion Move ASM history")
    Cursor = MetaCursor(BlobData)
    Header, _ = ReadModelHead(Cursor, True)
    if (
        Header.IntWidth != 4
        or Header.RootCount != 2
        or Header.FileVersion != 23200
        or Header.Flags != 3
    ):
        raise ValueError("Unsupported Fusion Move ASM history header")
    Initial, InitialSites = ReadMoveSection(Cursor, "Begin-of-ASM-History-Data")
    Stream = ReadStreamNode(ReadAsmRecord(Cursor, ReadAsmName(Cursor), 4))
    States: list[DeltaState] = []
    LatestSite = Cursor.Offset
    LatestEnd = LatestSite
    for SlotIndex in range(3):
        if ReadAsmName(Cursor) != "delta_state":
            raise ValueError("Missing Fusion Move ASM history slot")
        States.append(ReadStateNode(ReadAsmRecord(Cursor, "delta_state", 4)))
        if SlotIndex == 0:
            LatestEnd = Cursor.Offset
    if ReadAsmName(Cursor) != "End-of-ASM-History-Section":
        raise ValueError("Unexpected Fusion Move ASM history slot count")
    Trailing, TrailingSites = ReadMoveSection(Cursor, "End-of-ASM-data")
    Latest, Original, Earlier = States
    if (
        Cursor.Offset != len(BlobData)
        or len(Initial) < 2
        or Initial[0].Name != "asmheader"
        or any(Value.Name == "asmheader" for Value in Initial[1:] + Trailing)
        or not Trailing
        or (
            Stream.WorkingNode,
            Stream.ActiveNode,
            Stream.InitialNode,
            Stream.OwnerEntity,
        )
        != (-1, 0, 1, -1)
        or Stream.MaxStatesToKeep != 0
        or not 0 <= Original.StateId < Earlier.StateId == StartState < EndState
        or not Latest.StateId == Stream.CurrentStateId == Stream.MaxStateId == EndState
    ):
        raise ValueError("Fusion Move ASM history disagrees with feature state bounds")
    Changes = ReadSlotChanges(Latest, 0, -1, 2)
    _ = ReadSlotChanges(Original, 1, 2, -1)
    EarlierChanges = ReadSlotChanges(Earlier, 2, 0, 1)
    return AsmHistory(
        AsmTable(Header.RootCount, Initial),
        Initial + Trailing,
        InitialSites + TrailingSites,
        Changes,
        EarlierChanges,
        AsmLocation(LatestSite, LatestEnd),
    )


# prior geometry ordinals are reordered only inside the closed immutable body validation view
def ReadMovePrior(History: AsmHistory, BodyId: int) -> AsmTable:
    Prior = ReadAsmRevision(History, BodyId)
    Order = (
        0,
        Prior.BodyIndex,
        *(
            Index
            for Index in range(1, len(Prior.Table.Records))
            if Index != Prior.BodyIndex
        ),
    )
    Dense = {Identity: Index for Index, Identity in enumerate(Order)}
    return AsmTable(
        2,
        tuple(
            RemapAsmRefs(Prior.Table.Records[Identity], {}, Dense) for Identity in Order
        ),
    )


# exact before and after geometry plus retained face names establish an in place translation witness
def CheckMoveCache(
    BlobData: bytes,
    StartState: int,
    EndState: int,
    Handle: int,
    Handles: frozenset[int],
    Source: BrepModel,
    Result: BrepModel,
    CurveTags: tuple[int, ...],
) -> tuple[int, tuple[tuple[int, int, int, tuple[KAsmToken, ...]], ...]]:
    if type(StartState) is not int or type(EndState) is not int:
        raise ValueError("Fusion Move has no integer history state bounds")
    History = ReadMoveHist(BlobData, StartState, EndState)
    BodyId = ReadAsmBody(History.Initial, Handle, Handles)
    Prior = ReadMovePrior(History, BodyId)
    _ = ReadPrismCache(Prior, Handle, Handles, Source, CurveTags)
    Final, Evidence = ReadMoveNames(History.Initial)
    Before = ReadAsmPrism(Prior, 1, len(CurveTags), AllowIdentity=True)
    After = ReadAsmPrism(Final, BodyId, len(CurveTags), AllowIdentity=True)
    if Before.Names.keys() != After.Names.keys() or any(
        ReadAsmInt(History.Initial.Records[Value[2]], 15) in Terms
        for NameValue in Before.Names
        for _, _, Terms in NameValue
        for Value in Evidence
    ):
        raise ValueError(
            "Fusion Move does not retain distinct source and transform stage face names"
        )
    _ = ReadPrismCache(Final, Handle, Handles, Result, CurveTags)
    return BodyId, Evidence
