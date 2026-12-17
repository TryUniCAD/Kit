from convert.adapters.solidworks.Config.LegacyPointLayouts import (
    LegacyUnitEntry,
    UniqueDeclaration,
)
from convert.adapters.solidworks.Container.Archive import (
    KClassRefKind,
    KDefinitionKind,
    KObjectRefKind,
    ArchiveError,
    ReadTag,
)
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Container.LocalFrame import ReadLocalPart
from convert.adapters.solidworks.Resolved.ProfileEntry import ReadProfileHead
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.DimHandle import ReadDimRoute
from convert.adapters.solidworks.Sketch.Members import ReadLineItem, ReadPointMut


# the earlier resolved profile binds its sketch child by the loader's ordered feature fields
def LegacyProfileSlot(
    Resolved: bytes, Begin: int, End: int, Owner: int, Name: str
) -> int:
    Isolated = Resolved[Begin:End]
    Tag = ReadTag(Isolated, 0)
    RequireArch((Tag.kind, Tag.wide), (KClassRefKind, False), "compact profile name")
    Cursor = ArchiveCursor(Isolated, Tag.size, 1, {}, {})
    ActualName, FeatureId, _ = ReadProfileHead(Cursor, (0x40000000, 0xC0000000))
    RequireArch((ActualName, FeatureId), (Name, Owner), "resolved profile identity")
    SketchTag = ReadTag(Isolated, Cursor.Offset)
    RequireArch(
        (SketchTag.kind, SketchTag.wide),
        (KObjectRefKind, False),
        "compact resolved sketch link",
    )
    return SketchTag.index


# the relation path needs actual object definitions at every owned archive boundary
def TakeDefinition(Cursor: ArchiveCursor, ClassName: str) -> int:
    _, _, Index = Cursor.TakePointer((ClassName,), KDefinitionKind, CompactOnly=True)
    return Index


# the equation path's declared classes and component allocate the slots before the shared sketch
def LegacyEquationTarget(
    DataValue: bytes, SketchIndex: int, Name: str
) -> ArchiveCursor:
    UnitEntry = LegacyUnitEntry(DataValue)
    Manager, _ = UniqueDeclaration(DataValue, "moRelMgr_c")
    RequireArch(Manager > UnitEntry.offset, True, "relations follow the units")
    Definitions = (
        "moRelMgr_c",
        "moRelation_c",
        "moRelEquationSide_c",
        "moRelDimension_c",
        "moDimRefWrapper_c",
        "moSkDimHandleValG2_c",
    )
    FirstIndex = SketchIndex - 2 * len(Definitions) - 2
    RequireArch(FirstIndex >= UnitEntry.Counter, True, "unused relation archive slots")
    Cursor = ArchiveCursor(
        DataValue, Manager, FirstIndex, UnitEntry.Classes, UnitEntry.Objects
    )
    _ = TakeDefinition(Cursor, Definitions[0])
    (Count,) = Cursor.ReadInts("<H")
    RequireArch(Count > 0, True, "first saved equation exists")
    _ = TakeDefinition(Cursor, Definitions[1])
    Target, Delimiter, _ = Cursor.ReadText().partition(" = ")
    Dimension, Separator, SketchName = Target[1:-1].partition("@")
    RequireArch(
        bool(Delimiter and Dimension and Separator)
        and Target.startswith('"')
        and Target.endswith('"')
        and SketchName == Name,
        True,
        "equation target names the linked sketch",
    )
    RequireArch(Cursor.ReadInts("<Hi"), (520, 0), "legacy equation state")
    _ = TakeDefinition(Cursor, Definitions[2])
    RequireArch(Cursor.ReadInts("<H"), (1,), "one equation target")
    _ = TakeDefinition(Cursor, Definitions[3])
    RequireArch(Cursor.ReadInts("<H"), (0,), "empty dimension operand list")
    Cursor.ReadNull()
    _ = TakeDefinition(Cursor, Definitions[4])
    _ = Cursor.ReadPoint(1)
    _ = TakeDefinition(Cursor, Definitions[5])
    _, PartIndex = ReadLocalPart(Cursor, None)
    RequireArch(PartIndex, 2, "local equation component")
    RequireArch(ReadDimRoute(Cursor), (0, -1, 0), "legacy equation dimension route")
    RequireArch(TakeDefinition(Cursor, "sgSketch"), SketchIndex, "equation sketch")
    return Cursor


# the point table must finish on a typed line boundary and validate its inferred archive counter
def ReadLegacyPointTable(Parent: ArchiveCursor) -> tuple[int, ...]:
    Cursor = SketchArchive(Parent)
    Cursor.LegacyReferences = True
    Cursor.PointerEvents = []
    Count = Cursor.ReadCount()
    Ids = tuple(ReadPointMut(Cursor)[0] for _ in range(Count))
    Handles = [Event for Event in Cursor.PointerEvents if Event[3] == "sgLineHandle"]
    RequireArch(
        len(Handles) >= 2
        and Handles[0][1] == Parent.NextIndex
        and Handles[0][2] == KDefinitionKind
        and Handles[1][2] == KClassRefKind,
        True,
        "point handles corroborate the sketch archive index",
    )
    RequireArch(len(Ids) == len(set(Ids)), True, "unique saved sketch point identities")
    RequireArch(Cursor.ReadCount() > 0, True, "following sketch line table")
    _ = ReadLineItem(Cursor, Count, Modes=(0, 2))
    return Ids


# an unresolved or mismatched legacy archive must leave the external target unpublished
def LegacyProxyPoints(
    Configuration: bytes, Resolved: bytes, Begin: int, End: int, Owner: int, Name: str
) -> tuple[int, ...]:
    try:
        SketchIndex = LegacyProfileSlot(Resolved, Begin, End, Owner, Name)
        return ReadLegacyPointTable(
            LegacyEquationTarget(Configuration, SketchIndex, Name)
        )
    except ArchiveError:
        return ()
